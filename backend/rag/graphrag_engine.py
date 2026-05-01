"""GraphRAG engine combining graph traversal, vector search, and community summaries."""
import logging
from typing import List, Dict, Any, Optional
from backend.graph import GraphStore
from backend.rag.vector_store import VectorStore
from backend.rag.community_detector import CommunityDetector
from backend.rag.document_processor import DocumentProcessor
from backend.llm import llm_client

logger = logging.getLogger(__name__)


class GraphRAGEngine:
    """
    Full Microsoft-style GraphRAG implementation.
    
    Combines:
    1. Knowledge graph traversal
    2. Vector semantic search
    3. Hierarchical community detection
    4. Multi-level summarization
    """
    
    def __init__(
        self,
        graph_store: GraphStore,
        vector_store: VectorStore,
        document_processor: DocumentProcessor
    ):
        self.graph = graph_store
        self.vector = vector_store
        self.processor = document_processor
        self.community_detector = None
        self.indexed = False
    
    def index_graph(self, max_community_levels: int = 3):
        """
        Index the entire graph for GraphRAG.
        
        Steps:
        1. Generate entity descriptions
        2. Detect communities at multiple levels
        3. Generate community summaries
        4. Store everything in vector store
        """
        logger.info("Starting GraphRAG indexing...")
        
        # Step 1: Index entity descriptions
        logger.info("Indexing entity descriptions...")
        self._index_entities()
        
        # Step 2: Detect communities
        logger.info("Detecting communities...")
        # Convert to undirected graph for community detection
        undirected_graph = self.graph.graph.to_undirected()
        self.community_detector = CommunityDetector(undirected_graph)
        hierarchy = self.community_detector.detect_communities(max_community_levels)
        
        # Step 3: Generate and index community summaries
        logger.info("Generating community summaries...")
        for level in range(1, max_community_levels + 1):
            if level not in hierarchy:
                break
            self._index_communities(level)
        
        self.indexed = True
        logger.info("GraphRAG indexing complete!")
    
    def _index_entities(self):
        """Generate and store entity descriptions."""
        for node_id in self.graph.graph.nodes():
            entity_data = self.graph.get_node(node_id)
            if not entity_data:
                continue
            
            # Get neighbors for context
            neighbors = []
            for neighbor_id in self.graph.graph.neighbors(node_id):
                neighbor_data = self.graph.get_node(neighbor_id)
                if neighbor_data:
                    edge_data = self.graph.graph.get_edge_data(node_id, neighbor_id)
                    neighbors.append({
                        'name': neighbor_data.get('name', neighbor_id),
                        'relationship': edge_data.get('relationship', 'CONNECTED_TO')
                    })
            
            # Generate description
            description = self.processor.generate_entity_description(
                node_id, entity_data, neighbors
            )
            
            # Store in vector database
            self.vector.add_entity_document(
                entity_id=node_id,
                content=description,
                metadata={
                    'name': entity_data.get('name', node_id),
                    'type': entity_data.get('node_type', 'UNKNOWN'),
                    'risk_score': entity_data.get('risk_score', 0)
                }
            )
    
    def _index_communities(self, level: int):
        """Generate and store community summaries for a level."""
        if not self.community_detector:
            return
        
        stats = self.community_detector.get_community_stats(level)
        
        for comm_stat in stats:
            community_id = f"comm_L{level}_C{comm_stat['community_id']}"
            member_nodes = comm_stat['nodes']
            
            # Get entity data for members
            member_entities = []
            for node_id in member_nodes:
                entity_data = self.graph.get_node(node_id)
                if entity_data:
                    entity_data['id'] = node_id
                    member_entities.append(entity_data)
            
            # Get relationships within community
            subgraph = self.graph.graph.subgraph(member_nodes)
            relationships = []
            for u, v, data in subgraph.edges(data=True):
                relationships.append({
                    'source': u,
                    'target': v,
                    'type': data.get('relationship', 'CONNECTED_TO')
                })
            
            # Generate summary
            summary = self.processor.generate_community_summary(
                community_id=community_id,
                level=level,
                member_entities=member_entities,
                relationships=relationships
            )
            
            # Store in vector database
            self.vector.add_community_summary(
                community_id=community_id,
                summary=summary,
                level=level,
                metadata={
                    'size': len(member_nodes),
                    'density': comm_stat['density'],
                    'member_count': len(member_entities)
                }
            )
    
    def query(
        self,
        question: str,
        use_communities: bool = True,
        use_vector_search: bool = True,
        max_depth: int = 3
    ) -> Dict[str, Any]:
        """
        Execute GraphRAG query combining all retrieval methods.
        
        Returns comprehensive context for LLM generation.
        """
        if not self.indexed:
            logger.warning("Graph not indexed! Call index_graph() first.")
        
        context = {
            'question': question,
            'graph_entities': [],
            'vector_entities': [],
            'community_summaries': [],
            'combined_context': ''
        }
        
        # 1. Vector search for relevant entities
        if use_vector_search:
            vector_results = self.vector.search_entities(question, n_results=5)
            context['vector_entities'] = vector_results
            logger.info(f"Vector search found {len(vector_results)} relevant entities")
        
        # 2. Graph traversal from vector results
        start_nodes = [r['id'] for r in context['vector_entities'][:3]]
        if start_nodes:
            graph_context = self._traverse_from_nodes(start_nodes, max_depth)
            context['graph_entities'] = graph_context
            logger.info(f"Graph traversal found {len(graph_context)} connected entities")
        
        # 3. Community summaries (hierarchical context)
        if use_communities and self.community_detector:
            # Search at multiple levels
            for level in [3, 2, 1]:  # Start from highest level
                summaries = self.vector.search_communities(
                    question, level=level, n_results=2
                )
                context['community_summaries'].extend(summaries)
            logger.info(f"Retrieved {len(context['community_summaries'])} community summaries")
        
        # 4. Combine all context
        context['combined_context'] = self._build_combined_context(context)
        
        return context
    
    def _traverse_from_nodes(
        self, 
        start_nodes: List[str], 
        max_depth: int
    ) -> List[Dict[str, Any]]:
        """Traverse graph from starting nodes."""
        all_visited = {}
        
        for node_id in start_nodes:
            visited = self.graph.bfs_traversal(node_id, max_depth)
            all_visited.update(visited)
        
        # Get node details
        entities = []
        for node_id, depth in all_visited.items():
            node_data = self.graph.get_node(node_id)
            if node_data:
                node_data['id'] = node_id
                node_data['depth'] = depth
                entities.append(node_data)
        
        return entities
    
    def _build_combined_context(self, context: Dict[str, Any]) -> str:
        """Build unified context string for LLM."""
        parts = []
        
        # Community summaries (high-level context)
        if context['community_summaries']:
            parts.append("=== COMMUNITY CONTEXT ===")
            for i, comm in enumerate(context['community_summaries'][:3], 1):
                parts.append(f"\nCommunity {i} (Level {comm['metadata'].get('level', '?')}):")
                parts.append(comm['document'][:500])  # Truncate long summaries
        
        # Vector search results (most relevant entities)
        if context['vector_entities']:
            parts.append("\n\n=== MOST RELEVANT ENTITIES ===")
            for entity in context['vector_entities'][:5]:
                parts.append(f"\n{entity['document'][:300]}")
        
        # Graph traversal results (connected entities)
        if context['graph_entities']:
            parts.append("\n\n=== CONNECTED ENTITIES ===")
            entity_summary = []
            for entity in context['graph_entities'][:10]:
                name = entity.get('name', entity.get('id'))
                etype = entity.get('node_type', 'UNKNOWN')
                entity_summary.append(f"- {name} ({etype})")
            parts.append("\n".join(entity_summary))
        
        return "\n".join(parts)
    
    def generate_answer(self, question: str, context: Dict[str, Any]) -> str:
        """Generate final answer using LLM with full GraphRAG context."""
        prompt = f"""Answer this financial investigation question using the provided context.

QUESTION: {question}

CONTEXT:
{context['combined_context']}

Provide a comprehensive answer that:
1. Directly answers the question
2. References specific entities and relationships from the context
3. Highlights any risk factors or concerns
4. Suggests follow-up investigations if needed

Answer:"""
        
        system_prompt = """You are a senior financial crime investigator with access to a knowledge graph and community analysis. 
Provide clear, evidence-based answers citing specific entities and relationships."""
        
        try:
            answer = llm_client.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                model_type="reasoning"
            )
            return answer
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            return "Unable to generate answer due to LLM error."
