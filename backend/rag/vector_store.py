"""Vector store for document embeddings using ChromaDB."""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)


class VectorStore:
    """Manages document embeddings and semantic search."""
    
    def __init__(self, persist_dir: str = "./data/chromadb"):
        """Initialize ChromaDB and embedding model."""
        self.client = chromadb.Client(Settings(
            persist_directory=persist_dir,
            anonymized_telemetry=False
        ))
        
        # Use sentence-transformers for embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Collections for different document types
        self.entity_docs = self._get_or_create_collection("entity_documents")
        self.community_summaries = self._get_or_create_collection("community_summaries")
        self.investigation_reports = self._get_or_create_collection("investigation_reports")
        
        logger.info("VectorStore initialized with ChromaDB")
    
    def _get_or_create_collection(self, name: str):
        """Get or create a ChromaDB collection."""
        try:
            return self.client.get_collection(name)
        except Exception:
            return self.client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}
            )
    
    def add_entity_document(
        self, 
        entity_id: str, 
        content: str, 
        metadata: Dict[str, Any]
    ):
        """Add entity description/document to vector store."""
        embedding = self.embedding_model.encode(content).tolist()
        
        self.entity_docs.add(
            ids=[entity_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata]
        )
        logger.debug(f"Added entity document: {entity_id}")
    
    def add_community_summary(
        self,
        community_id: str,
        summary: str,
        level: int,
        metadata: Dict[str, Any]
    ):
        """Add community summary to vector store."""
        embedding = self.embedding_model.encode(summary).tolist()
        
        metadata["level"] = level
        
        self.community_summaries.add(
            ids=[community_id],
            embeddings=[embedding],
            documents=[summary],
            metadatas=[metadata]
        )
        logger.debug(f"Added community summary: {community_id} (level {level})")
    
    def search_entities(
        self, 
        query: str, 
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Semantic search for relevant entities."""
        query_embedding = self.embedding_model.encode(query).tolist()
        
        results = self.entity_docs.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )
        
        return self._format_results(results)
    
    def search_communities(
        self,
        query: str,
        level: Optional[int] = None,
        n_results: int = 3
    ) -> List[Dict[str, Any]]:
        """Search community summaries at specific level."""
        query_embedding = self.embedding_model.encode(query).tolist()
        
        where_filter = {"level": level} if level is not None else None
        
        results = self.community_summaries.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        return self._format_results(results)
    
    def get_entity_context(self, entity_id: str) -> Optional[str]:
        """Get stored context for an entity."""
        try:
            result = self.entity_docs.get(ids=[entity_id])
            if result and result['documents']:
                return result['documents'][0]
        except Exception as e:
            logger.warning(f"Failed to get entity context: {e}")
        return None
    
    def _format_results(self, results: Dict) -> List[Dict[str, Any]]:
        """Format ChromaDB results into clean structure."""
        formatted = []
        
        if not results['ids'] or not results['ids'][0]:
            return formatted
        
        for i in range(len(results['ids'][0])):
            formatted.append({
                'id': results['ids'][0][i],
                'document': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else None
            })
        
        return formatted
    
    def clear_collection(self, collection_name: str):
        """Clear all documents from a collection."""
        try:
            self.client.delete_collection(collection_name)
            self._get_or_create_collection(collection_name)
            logger.info(f"Cleared collection: {collection_name}")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
