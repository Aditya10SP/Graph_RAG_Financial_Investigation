"""Document processing and entity extraction for GraphRAG."""
from typing import List, Dict, Any
import logging
from backend.llm import llm_client

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents and generate entity descriptions and community summaries."""
    
    def generate_entity_description(
        self,
        entity_id: str,
        entity_data: Dict[str, Any],
        neighbors: List[Dict[str, Any]]
    ) -> str:
        """
        Generate rich textual description of an entity based on graph context.
        
        This creates searchable content for vector store.
        """
        entity_type = entity_data.get('node_type', 'UNKNOWN')
        entity_name = entity_data.get('name', entity_id)
        
        # Build context from neighbors
        neighbor_summary = []
        for neighbor in neighbors[:10]:  # Limit to 10 neighbors
            rel_type = neighbor.get('relationship', 'CONNECTED_TO')
            neighbor_name = neighbor.get('name', 'Unknown')
            neighbor_summary.append(f"{rel_type} {neighbor_name}")
        
        description = f"""Entity: {entity_name}
Type: {entity_type}
ID: {entity_id}

Attributes:
"""
        
        # Add all entity attributes
        for key, value in entity_data.items():
            if key not in ['node_type', 'name'] and value:
                description += f"- {key}: {value}\n"
        
        if neighbor_summary:
            description += f"\nRelationships:\n"
            description += "\n".join(f"- {rel}" for rel in neighbor_summary)
        
        return description
    
    def generate_community_summary(
        self,
        community_id: str,
        level: int,
        member_entities: List[Dict[str, Any]],
        relationships: List[Dict[str, Any]]
    ) -> str:
        """
        Generate LLM-powered summary of a community.
        
        This is the key GraphRAG feature: hierarchical summaries.
        """
        # Build context for LLM
        entities_text = "\n".join([
            f"- {e.get('name', e.get('id'))}: {e.get('node_type', 'UNKNOWN')}"
            for e in member_entities[:20]  # Limit context
        ])
        
        relationships_text = "\n".join([
            f"- {r.get('source')} {r.get('type', 'CONNECTED_TO')} {r.get('target')}"
            for r in relationships[:30]  # Limit context
        ])
        
        prompt = f"""Analyze this community of financial entities and provide a concise summary.

Community Level: {level}
Number of Entities: {len(member_entities)}
Number of Relationships: {len(relationships)}

Key Entities:
{entities_text}

Key Relationships:
{relationships_text}

Provide a 2-3 paragraph summary covering:
1. What type of entities are in this community (companies, people, accounts, etc.)
2. What are the main relationships and patterns
3. Any notable risk factors or interesting connections
4. The overall purpose or theme of this community

Keep it factual and concise."""
        
        try:
            summary = llm_client.generate(
                prompt=prompt,
                system_prompt="You are a financial crime analyst summarizing entity networks.",
                model_type="reasoning"
            )
            return summary
        except Exception as e:
            logger.error(f"Failed to generate community summary: {e}")
            # Fallback to simple summary
            return self._generate_simple_summary(
                community_id, level, member_entities, relationships
            )
    
    def _generate_simple_summary(
        self,
        community_id: str,
        level: int,
        member_entities: List[Dict[str, Any]],
        relationships: List[Dict[str, Any]]
    ) -> str:
        """Fallback summary without LLM."""
        entity_types = {}
        for entity in member_entities:
            etype = entity.get('node_type', 'UNKNOWN')
            entity_types[etype] = entity_types.get(etype, 0) + 1
        
        rel_types = {}
        for rel in relationships:
            rtype = rel.get('type', 'CONNECTED')
            rel_types[rtype] = rel_types.get(rtype, 0) + 1
        
        summary = f"""Community {community_id} (Level {level})

This community contains {len(member_entities)} entities:
"""
        
        for etype, count in entity_types.items():
            summary += f"- {count} {etype} entities\n"
        
        summary += f"\nWith {len(relationships)} relationships:\n"
        
        for rtype, count in rel_types.items():
            summary += f"- {count} {rtype} connections\n"
        
        return summary
    
    def extract_key_claims(self, text: str) -> List[str]:
        """Extract key factual claims from text for indexing."""
        prompt = f"""Extract 3-5 key factual claims from this text. Each claim should be a single sentence.

Text:
{text}

Return as JSON array: {{"claims": ["claim 1", "claim 2", ...]}}"""
        
        try:
            result = llm_client.generate_json(
                prompt=prompt,
                model_type="fast"
            )
            return result.get("claims", [])
        except Exception as e:
            logger.error(f"Failed to extract claims: {e}")
            return []
