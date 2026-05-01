#!/usr/bin/env python3
"""CLI script to index the graph for GraphRAG."""
import sys
import os
import logging

# Add parent directory to path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.graph import GraphStore
from backend.rag import VectorStore, DocumentProcessor
from backend.rag.graphrag_engine import GraphRAGEngine
from backend.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Index the knowledge graph for GraphRAG."""
    print("=" * 60)
    print("GraphRAG Indexing Tool")
    print("=" * 60)
    print()
    
    try:
        # Initialize components
        print("Initializing components...")
        graph_store = GraphStore(settings.graph_path)
        vector_store = VectorStore(settings.chroma_persist_dir)
        document_processor = DocumentProcessor()
        
        print(f"Graph loaded: {graph_store.graph.number_of_nodes()} nodes, "
              f"{graph_store.graph.number_of_edges()} edges")
        print()
        
        # Create GraphRAG engine
        graphrag_engine = GraphRAGEngine(graph_store, vector_store, document_processor)
        
        # Run indexing
        print("Starting indexing process...")
        print("This may take several minutes depending on graph size.")
        print()
        
        graphrag_engine.index_graph(max_community_levels=3)
        
        print()
        print("=" * 60)
        print("✓ Indexing completed successfully!")
        print("=" * 60)
        print()
        print("You can now use the GraphRAG query endpoint:")
        print("  POST /graphrag/query")
        print()
        
        return 0
        
    except Exception as e:
        logger.error(f"Indexing failed: {e}", exc_info=True)
        print()
        print("=" * 60)
        print("✗ Indexing failed!")
        print("=" * 60)
        print(f"Error: {e}")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
