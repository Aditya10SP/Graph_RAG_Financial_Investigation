"""Financial NER using spaCy + LLM enrichment."""
import logging
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from backend.llm import llm_client

logger = logging.getLogger(__name__)


@dataclass
class FinancialEntity:
    """Financial entity extracted from text."""
    text: str
    entity_type: str  # PERSON, COMPANY, ACCOUNT, TRANSACTION, JURISDICTION, etc.
    start_char: int
    end_char: int
    confidence: float
    attributes: Dict[str, Any]


class FinancialNER:
    """Extract financial entities from unstructured text."""
    
    def __init__(self):
        """Initialize NER."""
        self.spacy_model = None
        try:
            import spacy
            # Try to load transformer model, fallback to smaller model
            try:
                self.spacy_model = spacy.load("en_core_web_trf")
                logger.info("Loaded spaCy transformer model")
            except:
                try:
                    self.spacy_model = spacy.load("en_core_web_sm")
                    logger.info("Loaded spaCy small model (transformer not available)")
                except:
                    logger.warning("No spaCy model available. Install with: python -m spacy download en_core_web_sm")
        except ImportError:
            logger.warning("spaCy not installed. Entity extraction will use LLM only.")
    
    def extract_entities(self, text: str) -> List[FinancialEntity]:
        """
        Extract financial entities from text.
        
        Args:
            text: Input text
            
        Returns:
            List of extracted entities
        """
        entities = []
        
        # Use spaCy if available
        if self.spacy_model:
            entities.extend(self._extract_with_spacy(text))
        
        # Enrich with LLM classification
        entities = self._enrich_with_llm(text, entities)
        
        return entities
    
    def _extract_with_spacy(self, text: str) -> List[FinancialEntity]:
        """Extract entities using spaCy."""
        doc = self.spacy_model(text)
        entities = []
        
        for ent in doc.ents:
            # Map spaCy entity types to financial types
            entity_type = self._map_spacy_type(ent.label_)
            
            entity = FinancialEntity(
                text=ent.text,
                entity_type=entity_type,
                start_char=ent.start_char,
                end_char=ent.end_char,
                confidence=0.7,  # Base confidence for spaCy
                attributes={}
            )
            entities.append(entity)
        
        return entities
    
    def _map_spacy_type(self, spacy_type: str) -> str:
        """Map spaCy entity types to financial entity types."""
        mapping = {
            "PERSON": "PERSON",
            "ORG": "COMPANY",
            "GPE": "JURISDICTION",
            "MONEY": "TRANSACTION",
            "DATE": "DATE",
            "CARDINAL": "AMOUNT"
        }
        return mapping.get(spacy_type, "UNKNOWN")
    
    def _enrich_with_llm(self, text: str, entities: List[FinancialEntity]) -> List[FinancialEntity]:
        """Enrich entities with LLM classification."""
        if not entities:
            # If no spaCy entities, use LLM to extract
            return self._extract_with_llm(text)
        
        # Use LLM to classify ambiguous entities
        for entity in entities:
            if entity.entity_type in ["UNKNOWN", "COMPANY"]:
                entity_type, confidence = self.classify_with_groq(entity.text, text)
                entity.entity_type = entity_type
                entity.confidence = confidence
        
        return entities
    
    def _extract_with_llm(self, text: str) -> List[FinancialEntity]:
        """Extract entities using LLM only."""
        prompt = f"""Extract financial entities from this text. Identify:
- PERSON: Individual names
- COMPANY: Company/organization names
- ACCOUNT: Account numbers or identifiers
- TRANSACTION: Transaction IDs or references
- JURISDICTION: Countries or jurisdictions
- AMOUNT: Monetary amounts

Text: {text[:1000]}

Return JSON array with format:
[{{"text": "entity text", "type": "PERSON|COMPANY|ACCOUNT|TRANSACTION|JURISDICTION|AMOUNT", "confidence": 0.0-1.0}}]
"""
        
        try:
            result = llm_client.generate_json(prompt, model_type="fast")
            entities = []
            
            if isinstance(result, list):
                for item in result:
                    entity = FinancialEntity(
                        text=item.get("text", ""),
                        entity_type=item.get("type", "UNKNOWN"),
                        start_char=text.find(item.get("text", "")),
                        end_char=text.find(item.get("text", "")) + len(item.get("text", "")),
                        confidence=item.get("confidence", 0.5),
                        attributes={}
                    )
                    entities.append(entity)
            
            return entities
        except Exception as e:
            logger.error(f"LLM entity extraction failed: {e}")
            return []
    
    def classify_with_groq(self, entity_text: str, context: str) -> Tuple[str, float]:
        """Use LLM for ambiguous entity classification."""
        prompt = f"""Classify this entity in financial crime context:

Entity: "{entity_text}"
Context: {context[:500]}

Classify as one of: PERSON, COMPANY, ACCOUNT, TRANSACTION, JURISDICTION, REGULATION, SAR, SANCTION_ENTRY

Return JSON: {{"type": "...", "confidence": 0.0-1.0}}
"""
        
        try:
            result = llm_client.generate_json(prompt, model_type="fast")
            return result.get("type", "UNKNOWN"), result.get("confidence", 0.5)
        except Exception as e:
            logger.error(f"Entity classification failed: {e}")
            return "UNKNOWN", 0.3
    
    def extract_entity_attributes(self, entity: FinancialEntity, context: str) -> Dict[str, Any]:
        """Extract additional attributes for entity."""
        prompt = f"""Extract attributes for this financial entity:

Entity: "{entity.text}" (Type: {entity.entity_type})
Context: {context[:500]}

Extract relevant attributes like:
- For PERSON: nationality, date_of_birth, pep_status
- For COMPANY: jurisdiction, registration_number, company_type
- For TRANSACTION: amount, currency, date

Return JSON with extracted attributes.
"""
        
        try:
            return llm_client.generate_json(prompt, model_type="fast")
        except Exception as e:
            logger.error(f"Attribute extraction failed: {e}")
            return {}
