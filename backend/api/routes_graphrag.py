"""GraphRAG API routes - Full Microsoft-style GraphRAG implementation."""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import logging
from backend.graph import GraphStore
from backend.rag import VectorStore, DocumentProcessor
from backend.rag.graphrag_engine import GraphRAGEngine
from backend.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/graphrag", tags=["graphrag"])

# Initialize components
graph_store = GraphStore(settings.graph_path)
vector_store = VectorStore(settings.chroma_persist_dir)
document_processor = DocumentProcessor()
graphrag_engine = GraphRAGEngine(graph_store, vector_store, document_processor)

# Track indexing status
indexing_status = {
    'indexed': False,
    'in_progress': False,
    'error': None
}


class GraphRAGQueryRequest(BaseModel):
    """GraphRAG query request."""
    query: str
    use_communities: bool = True
    use_vector_search: bool = True
    max_depth: int = 3


class GraphRAGQueryResponse(BaseModel):
    """GraphRAG query response."""
    query: str
    answer: str
    context: dict
    method: str = "graphrag"


class IndexRequest(BaseModel):
    """Index request."""
    max_community_levels: int = 3
    force_reindex: bool = False


@router.post("/query", response_model=GraphRAGQueryResponse)
async def graphrag_query(request: GraphRAGQueryRequest):
    """
    Execute GraphRAG query with full context retrieval.
    
    This uses:
    - Vector semantic search
    - Graph traversal
    - Community summaries
    - LLM generation
    """
    if not indexing_status['indexed']:
        raise HTTPException(
            status_code=400,
            detail="Graph not indexed. Call POST /graphrag/index first."
        )
    
    try:
        # Retrieve context using GraphRAG
        context = graphrag_engine.query(
            question=request.query,
            use_communities=request.use_communities,
            use_vector_search=request.use_vector_search,
            max_depth=request.max_depth
        )
        
        # Generate answer
        answer = graphrag_engine.generate_answer(request.query, context)
        
        return GraphRAGQueryResponse(
            query=request.query,
            answer=answer,
            context={
                'vector_entities_count': len(context['vector_entities']),
                'graph_entities_count': len(context['graph_entities']),
                'community_summaries_count': len(context['community_summaries']),
                'has_combined_context': bool(context['combined_context']),
                # Add detailed data for frontend visualization with FULL entity information
                'vector_entities': [
                    {
                        'id': e.get('id', 'unknown'),
                        'document': e.get('document', ''),
                        'metadata': e.get('metadata', {}),
                        'distance': e.get('distance', None)
                    }
                    for e in context['vector_entities'][:5]
                ],
                'graph_entities': [
                    {
                        'id': e.get('id', 'unknown'),
                        'name': e.get('name', e.get('id', 'Unknown')),
                        'node_type': e.get('node_type', 'UNKNOWN'),
                        'type': e.get('node_type', 'UNKNOWN'),
                        'depth': e.get('depth', 0),
                        'risk_score': e.get('risk_score', 0),
                        'jurisdiction': e.get('jurisdiction'),
                        'sanction_status': e.get('sanction_status', False),
                        'pep_status': e.get('pep_status', False)
                    }
                    for e in context['graph_entities'][:10]
                ],
                'community_summaries': [
                    {
                        'id': c.get('id', 'unknown'),
                        'document': c.get('document', ''),
                        'metadata': c.get('metadata', {})
                    }
                    for c in context['community_summaries'][:3]
                ],
                'combined_context_preview': context['combined_context'][:1500] if context['combined_context'] else ''
            }
        )
        
    except Exception as e:
        logger.error(f"GraphRAG query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index")
async def index_graph(request: IndexRequest, background_tasks: BackgroundTasks):
    """
    Index the knowledge graph for GraphRAG.
    
    This process:
    1. Generates entity descriptions
    2. Detects hierarchical communities
    3. Creates community summaries
    4. Stores everything in vector database
    
    Can take several minutes for large graphs.
    """
    if indexing_status['in_progress']:
        return {
            'status': 'already_in_progress',
            'message': 'Indexing is already running'
        }
    
    if indexing_status['indexed'] and not request.force_reindex:
        return {
            'status': 'already_indexed',
            'message': 'Graph already indexed. Use force_reindex=true to reindex.'
        }
    
    # Run indexing in background
    background_tasks.add_task(
        _run_indexing,
        max_community_levels=request.max_community_levels
    )
    
    indexing_status['in_progress'] = True
    indexing_status['error'] = None
    
    return {
        'status': 'started',
        'message': 'Indexing started in background. Check /graphrag/status for progress.'
    }


@router.get("/status")
async def get_status():
    """Get GraphRAG indexing status."""
    return {
        'indexed': indexing_status['indexed'],
        'in_progress': indexing_status['in_progress'],
        'error': indexing_status['error'],
        'graph_stats': {
            'nodes': graph_store.graph.number_of_nodes(),
            'edges': graph_store.graph.number_of_edges()
        }
    }


@router.post("/clear")
async def clear_index():
    """Clear all indexed data and reset."""
    try:
        vector_store.clear_collection("entity_documents")
        vector_store.clear_collection("community_summaries")
        
        indexing_status['indexed'] = False
        indexing_status['in_progress'] = False
        indexing_status['error'] = None
        
        return {
            'status': 'cleared',
            'message': 'All indexed data cleared'
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _run_indexing(max_community_levels: int):
    """Background task to run indexing."""
    try:
        logger.info("Starting GraphRAG indexing...")
        graphrag_engine.index_graph(max_community_levels)
        
        indexing_status['indexed'] = True
        indexing_status['in_progress'] = False
        indexing_status['error'] = None
        
        logger.info("GraphRAG indexing completed successfully")
        
    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        indexing_status['indexed'] = False
        indexing_status['in_progress'] = False
        indexing_status['error'] = str(e)


@router.get("/communities/{level}")
async def get_communities(level: int):
    """Get community information at a specific level."""
    if not indexing_status['indexed']:
        raise HTTPException(
            status_code=400,
            detail="Graph not indexed"
        )
    
    if not graphrag_engine.community_detector:
        raise HTTPException(
            status_code=400,
            detail="Community detection not available"
        )
    
    stats = graphrag_engine.community_detector.get_community_stats(level)
    
    return {
        'level': level,
        'community_count': len(stats),
        'communities': stats
    }
