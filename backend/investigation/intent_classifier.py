"""Intent classification for investigation queries."""
import logging
from enum import Enum
from backend.llm import llm_client

logger = logging.getLogger(__name__)


class InvestigationType(Enum):
    """Types of investigations."""
    OWNERSHIP_TRACE = "ownership_trace"
    SANCTIONS_CHECK = "sanctions_check"
    NETWORK_MAPPING = "network_mapping"
    TYPOLOGY_MATCH = "typology_match"
    REGULATORY_LOOKUP = "regulatory_lookup"
    TRANSACTION_TRACE = "transaction_trace"
    COMPARATIVE = "comparative"
    PEP_CHECK = "pep_check"


class IntentClassifier:
    """Classify investigation query intent."""
    
    def classify(self, query: str) -> InvestigationType:
        """
        Classify investigation intent from natural language query.
        
        Args:
            query: Natural language investigation question
            
        Returns:
            Investigation type
        """
        prompt = f"""Classify this financial investigation query into ONE of these types:

1. OWNERSHIP_TRACE: Questions about who owns/controls entities, ownership chains, beneficial owners
2. SANCTIONS_CHECK: Questions about sanctions lists, OFAC, sanctioned entities, connections to sanctioned parties
3. NETWORK_MAPPING: Questions about showing all connections, relationships, networks around an entity
4. TYPOLOGY_MATCH: Questions about money laundering patterns, suspicious patterns, typologies
5. REGULATORY_LOOKUP: Questions about regulations, compliance requirements, regulatory obligations
6. TRANSACTION_TRACE: Questions about following money, transaction flows, fund movements
7. COMPARATIVE: Questions comparing multiple entities, finding similarities/differences
8. PEP_CHECK: Questions about politically exposed persons, PEP connections, PEP status

Query: "{query}"

Return JSON: {{"type": "OWNERSHIP_TRACE|SANCTIONS_CHECK|NETWORK_MAPPING|TYPOLOGY_MATCH|REGULATORY_LOOKUP|TRANSACTION_TRACE|COMPARATIVE|PEP_CHECK", "confidence": 0.0-1.0}}
"""
        
        try:
            result = llm_client.generate_json(prompt, model_type="fast")
            intent_str = result.get("type", "NETWORK_MAPPING")
            
            # Map to enum
            try:
                return InvestigationType(intent_str.lower())
            except ValueError:
                logger.warning(f"Unknown intent type: {intent_str}, defaulting to NETWORK_MAPPING")
                return InvestigationType.NETWORK_MAPPING
                
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return InvestigationType.NETWORK_MAPPING


# Global instance
intent_classifier = IntentClassifier()
