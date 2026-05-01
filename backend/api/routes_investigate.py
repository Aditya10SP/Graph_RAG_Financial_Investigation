"""Investigation API routes."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime
from backend.graph import GraphStore
from backend.investigation import intent_classifier, InvestigationType
from backend.llm import llm_client
from backend.config import settings

router = APIRouter(prefix="/investigate", tags=["investigation"])

# Initialize graph store
graph_store = GraphStore(settings.graph_path)


class InvestigationRequest(BaseModel):
    """Investigation request model."""
    query: str
    max_depth: int = 4
    context_entity_ids: Optional[List[str]] = None


class InvestigationResponse(BaseModel):
    """Investigation response model."""
    case_id: str
    query: str
    intent: str
    status: str
    key_findings: List[str]
    reasoning_chain: List[dict]
    risk_assessment: dict
    recommended_actions: List[str]
    evidence_gaps: List[str]
    subgraph_node_ids: List[str]
    confidence_score: float
    created_at: str


@router.post("/", response_model=InvestigationResponse)
async def run_investigation(request: InvestigationRequest):
    """
    Execute multi-hop investigation query using GraphRAG.
    
    This is the core investigation endpoint that:
    1. Classifies the investigation intent
    2. Extracts entities from the query
    3. Performs graph traversal
    4. Assembles evidence
    5. Generates investigation report using LLM
    """
    case_id = str(uuid.uuid4())
    
    try:
        # Step 1: Classify intent
        intent = intent_classifier.classify(request.query)
        
        # Step 2: Extract entities from query
        entities = await extract_entities_from_query(request.query)
        
        if not entities and not request.context_entity_ids:
            return InvestigationResponse(
                case_id=case_id,
                query=request.query,
                intent=intent.value,
                status="FAILED",
                key_findings=["No entities found in query. Please specify entity names or IDs."],
                reasoning_chain=[],
                risk_assessment={"overall_risk": "UNKNOWN"},
                recommended_actions=["Rephrase query with specific entity names"],
                evidence_gaps=["Entity identification"],
                subgraph_node_ids=[],
                confidence_score=0.0,
                created_at=datetime.now().isoformat()
            )
        
        # Use context entities if provided
        start_nodes = request.context_entity_ids or entities
        
        # Step 3: Graph traversal based on intent
        traversal_result = await perform_traversal(
            start_nodes=start_nodes,
            intent=intent,
            max_depth=request.max_depth
        )
        
        # Step 4: Generate investigation report
        report = await generate_investigation_report(
            query=request.query,
            intent=intent,
            traversal_result=traversal_result
        )
        
        return InvestigationResponse(
            case_id=case_id,
            query=request.query,
            intent=intent.value,
            status="COMPLETED",
            key_findings=report.get("key_findings", []),
            reasoning_chain=report.get("reasoning_chain", []),
            risk_assessment=report.get("risk_assessment", {}),
            recommended_actions=report.get("recommended_actions", []),
            evidence_gaps=report.get("evidence_gaps", []),
            subgraph_node_ids=traversal_result.get("visited_nodes", []),
            confidence_score=report.get("confidence_score", 0.5),
            created_at=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Investigation failed: {str(e)}")


async def extract_entities_from_query(query: str) -> List[str]:
    """Extract entity IDs from query using fuzzy matching."""
    # Get all nodes from graph
    all_nodes = list(graph_store.graph.nodes(data=True))
    
    # Create a mapping of entity names to IDs
    entity_map = {}
    for node_id, data in all_nodes:
        name = data.get("name", "")
        if name:
            entity_map[name.lower()] = node_id
            # Also add partial matches
            for word in name.lower().split():
                if len(word) > 3:  # Only meaningful words
                    entity_map[word] = node_id
    
    # Fuzzy matching
    query_lower = query.lower()
    matched_entities = []
    
    # First try exact phrase matching
    for name, node_id in entity_map.items():
        if name in query_lower and node_id not in matched_entities:
            matched_entities.append(node_id)
    
    # If no matches, try word-by-word
    if not matched_entities:
        query_words = query_lower.split()
        for word in query_words:
            if len(word) > 3:
                for name, node_id in entity_map.items():
                    if word in name and node_id not in matched_entities:
                        matched_entities.append(node_id)
    
    return matched_entities[:5]  # Limit to 5 entities


async def perform_traversal(
    start_nodes: List[str],
    intent: InvestigationType,
    max_depth: int
) -> dict:
    """Perform graph traversal based on investigation intent."""
    # Select edge types based on intent
    edge_types = None
    
    if intent == InvestigationType.OWNERSHIP_TRACE:
        edge_types = ["OWNS", "BENEFICIAL_OWNER_OF", "CONTROLS"]
    elif intent == InvestigationType.SANCTIONS_CHECK:
        edge_types = None  # Check all relationships
    elif intent == InvestigationType.PEP_CHECK:
        edge_types = ["FAMILY_MEMBER_OF", "ASSOCIATED_WITH", "DIRECTS", "OWNS"]
    elif intent == InvestigationType.TRANSACTION_TRACE:
        edge_types = ["TRANSACTS_WITH", "CONTROLS"]
    
    # Perform BFS from all start nodes
    all_visited = {}
    
    for start_node in start_nodes:
        visited = graph_store.bfs_traversal(start_node, max_depth, edge_types)
        all_visited.update(visited)
    
    # Get subgraph
    subgraph = graph_store.subgraph(set(all_visited.keys()))
    
    # Collect node details
    nodes_data = []
    for node_id in all_visited.keys():
        node = graph_store.get_node(node_id)
        if node:
            nodes_data.append({
                "node_id": node_id,
                "depth": all_visited[node_id],
                "data": node
            })
    
    return {
        "visited_nodes": list(all_visited.keys()),
        "node_count": len(all_visited),
        "edge_count": subgraph.number_of_edges(),
        "nodes_data": nodes_data,
        "max_depth_reached": max(all_visited.values()) if all_visited else 0
    }


async def generate_investigation_report(
    query: str,
    intent: InvestigationType,
    traversal_result: dict
) -> dict:
    """Generate investigation report using LLM."""
    # Construct context from graph traversal
    nodes_summary = []
    for node_info in traversal_result.get("nodes_data", [])[:20]:  # Limit to 20 nodes
        node_data = node_info["data"]
        nodes_summary.append(
            f"- {node_data.get('name', node_info['node_id'])} "
            f"(Type: {node_data.get('node_type', 'UNKNOWN')}, "
            f"Depth: {node_info['depth']})"
        )
    
    context = "\n".join(nodes_summary)
    
    system_prompt = """You are a senior AML investigator analyzing financial crime networks. 
Provide clear, actionable findings based on the graph data provided."""
    
    prompt = f"""Analyze this financial investigation:

QUESTION: {query}
INVESTIGATION TYPE: {intent.value}

ENTITY NETWORK (nodes found in graph traversal):
{context}

GRAPH STATISTICS:
- Total entities analyzed: {traversal_result.get('node_count', 0)}
- Relationships found: {traversal_result.get('edge_count', 0)}
- Maximum depth reached: {traversal_result.get('max_depth_reached', 0)}

Provide your analysis in this JSON format:
{{
    "key_findings": ["finding 1", "finding 2", "finding 3"],
    "reasoning_chain": [
        {{"step": 1, "reasoning": "explanation"}},
        {{"step": 2, "reasoning": "explanation"}}
    ],
    "risk_assessment": {{
        "overall_risk": "LOW|MEDIUM|HIGH|CRITICAL",
        "risk_factors": ["factor 1", "factor 2"]
    }},
    "recommended_actions": ["action 1", "action 2"],
    "evidence_gaps": ["gap 1", "gap 2"],
    "confidence_score": 0.0-1.0
}}
"""
    
    try:
        result = llm_client.generate_json(prompt, system_prompt, model_type="reasoning")
        return result
    except Exception as e:
        # Fallback response
        return {
            "key_findings": [f"Found {traversal_result.get('node_count', 0)} related entities"],
            "reasoning_chain": [{"step": 1, "reasoning": "Graph traversal completed"}],
            "risk_assessment": {"overall_risk": "UNKNOWN", "risk_factors": []},
            "recommended_actions": ["Review entity relationships manually"],
            "evidence_gaps": ["LLM analysis unavailable"],
            "confidence_score": 0.3
        }


@router.get("/history")
async def get_investigation_history():
    """Get investigation history."""
    # TODO: Implement database storage for investigations
    return {
        "investigations": [],
        "total": 0
    }


@router.get("/test-entities")
async def test_entities():
    """Test endpoint to see all entities in the graph."""
    all_nodes = list(graph_store.graph.nodes(data=True))
    entities = []
    
    for node_id, data in all_nodes[:20]:  # Limit to first 20
        entities.append({
            "id": node_id,
            "name": data.get("name", "N/A"),
            "type": data.get("node_type", "UNKNOWN")
        })
    
    return {
        "total_entities": len(all_nodes),
        "sample_entities": entities
    }
