"""
Semantic Profiler Module
Uses local LLM (Ollama) to analyze document content and generate semantic profiles
"""
import json
import logging
from typing import Dict, Optional, Any
from datetime import datetime

try:
    import ollama
except ImportError:
    ollama = None


logger = logging.getLogger(__name__)


class SemanticProfile:
    """Structured semantic profile for a document"""
    
    def __init__(
        self,
        document_type: str,
        entities: list,
        time_reference: Optional[str],
        importance_level: str,
        recurrence_pattern: Optional[str],
        confidence_score: float,
        suggested_category: str,
        reasoning: str
    ):
        self.document_type = document_type
        self.entities = entities
        self.time_reference = time_reference
        self.importance_level = importance_level
        self.recurrence_pattern = recurrence_pattern
        self.confidence_score = confidence_score
        self.suggested_category = suggested_category
        self.reasoning = reasoning
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert profile to dictionary"""
        return {
            'document_type': self.document_type,
            'entities': self.entities,
            'time_reference': self.time_reference,
            'importance_level': self.importance_level,
            'recurrence_pattern': self.recurrence_pattern,
            'confidence_score': self.confidence_score,
            'suggested_category': self.suggested_category,
            'reasoning': self.reasoning,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SemanticProfile':
        """Create profile from dictionary"""
        return cls(
            document_type=data.get('document_type', 'unknown'),
            entities=data.get('entities', []),
            time_reference=data.get('time_reference'),
            importance_level=data.get('importance_level', 'medium'),
            recurrence_pattern=data.get('recurrence_pattern'),
            confidence_score=data.get('confidence_score', 0.5),
            suggested_category=data.get('suggested_category', 'Uncategorized'),
            reasoning=data.get('reasoning', 'No reasoning provided')
        )


class SemanticProfiler:
    """Generates semantic profiles using local LLM"""
    
    def __init__(self, model_name: str = "llama2", host: str = "http://localhost:11434"):
        """
        Initialize semantic profiler
        
        Args:
            model_name: Ollama model name
            host: Ollama host URL
        """
        self.model_name = model_name
        self.host = host
        
        if ollama is None:
            logger.error("Ollama library not installed")
            raise ImportError("ollama package is required")
        
        # Test connection
        try:
            # Set custom host if needed
            if host != "http://localhost:11434":
                # Note: ollama library may need environment variable or client configuration
                pass
            
            logger.info(f"Semantic profiler initialized with model: {model_name}")
        except Exception as e:
            logger.warning(f"Could not verify Ollama connection: {e}")
    
    def analyze(self, text: str, filename: str = "") -> Optional[SemanticProfile]:
        """
        Analyze document text and generate semantic profile
        
        Args:
            text: Document text content
            filename: Original filename (for context)
            
        Returns:
            SemanticProfile or None if analysis failed
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for analysis")
            return None
        
        try:
            prompt = self._build_prompt(text, filename)
            response = self._query_llm(prompt)
            
            if response:
                profile = self._parse_response(response)
                return profile
            else:
                logger.error("No response from LLM")
                return None
                
        except Exception as e:
            logger.error(f"Error in semantic analysis: {e}")
            return None
    
    def _build_prompt(self, text: str, filename: str) -> str:
        """Build prompt for LLM"""
        # Determine likely category based on keywords in text
        text_lower = text[:600].lower()
        
        # Give helpful hints based on content
        hint = ""
        if any(word in text_lower for word in ['invoice', 'bill', 'payment', 'amount', '$', 'total']):
            hint = "Hint: This looks like a financial document"
        elif any(word in text_lower for word in ['meeting', 'agenda', 'attendees', 'discussion']):
            hint = "Hint: This looks like meeting notes"
        elif any(word in text_lower for word in ['research', 'study', 'abstract', 'findings', 'methodology']):
            hint = "Hint: This looks like a research document"
        elif any(word in text_lower for word in ['dear', 'sincerely', 'love', 'regards']):
            hint = "Hint: This looks like a personal letter"
        elif any(word in text_lower for word in ['report', 'summary', 'analysis', 'results']):
            hint = "Hint: This looks like a report"
        
        prompt = f"""Classify this document. Return ONLY JSON, no other text.

Document: {filename}
Content: {text[:500]}
{hint}

Examples:
- Invoice → {{"document_type": "invoice", "suggested_category": "Finance/Invoices", "confidence_score": 0.9}}
- Meeting notes → {{"document_type": "meeting_notes", "suggested_category": "Work/Meetings", "confidence_score": 0.85}}
- Research paper → {{"document_type": "research", "suggested_category": "Research/Papers", "confidence_score": 0.88}}
- Personal letter → {{"document_type": "personal_letter", "suggested_category": "Personal/Letters", "confidence_score": 0.9}}

Return JSON only:
{{
  "document_type": "invoice",
  "entities": [],
  "time_reference": null,
  "importance_level": "medium",
  "recurrence_pattern": null,
  "confidence_score": 0.85,
  "suggested_category": "Finance/Invoices",
  "reasoning": "Brief reason"
}}"""
        
        return prompt
    
    def _query_llm(self, prompt: str) -> Optional[str]:
        """Query Ollama LLM"""
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    'temperature': 0.1,  # Very low temperature for consistent JSON
                    'top_p': 0.9,
                    'num_predict': 300,  # Limit response length
                }
            )
            
            if response and 'response' in response:
                return response['response']
            else:
                logger.error("Invalid response format from Ollama")
                return None
                
        except Exception as e:
            logger.error(f"Error querying Ollama: {e}")
            return None
    
    def _parse_response(self, response: str) -> Optional[SemanticProfile]:
        """Parse LLM response into SemanticProfile"""
        try:
            # Clean the response - remove common prefixes
            cleaned = response.strip()
            
            # Remove markdown code blocks if present
            if cleaned.startswith('```'):
                # Find the first { after ```
                start = cleaned.find('{')
                end = cleaned.rfind('}')
                if start >= 0 and end > start:
                    cleaned = cleaned[start:end+1]
            
            # Try to extract JSON from response
            start = cleaned.find('{')
            end = cleaned.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = cleaned[start:end]
                
                # Try to fix common JSON issues with small models
                # Sometimes they add extra closing braces or text after
                try:
                    data = json.loads(json_str)
                except json.JSONDecodeError:
                    # Try parsing just up to the first complete object
                    brace_count = 0
                    for i, char in enumerate(json_str):
                        if char == '{':
                            brace_count += 1
                        elif char == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                json_str = json_str[:i+1]
                                break
                    data = json.loads(json_str)
                
                # Validate and clean data
                if 'document_type' not in data:
                    data['document_type'] = 'unknown'
                if 'confidence_score' not in data:
                    data['confidence_score'] = 0.5
                if 'suggested_category' not in data:
                    data['suggested_category'] = 'Uncategorized'
                if 'reasoning' not in data:
                    data['reasoning'] = 'No reasoning provided'
                
                # Clean up suggested_category - remove pipe characters
                category = str(data['suggested_category'])
                if '|' in category:
                    # Take the first category before the pipe
                    category = category.split('|')[0].strip()
                    logger.warning(f"Cleaned category with pipes: {data['suggested_category']} -> {category}")
                data['suggested_category'] = category
                
                # Ensure confidence is in valid range
                confidence = float(data['confidence_score'])
                data['confidence_score'] = max(0.0, min(1.0, confidence))
                
                profile = SemanticProfile.from_dict(data)
                logger.info(f"Profile created: {profile.suggested_category} (confidence: {profile.confidence_score})")
                return profile
            else:
                logger.error("Could not find JSON in response")
                return self._create_fallback_profile()
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {e}")
            logger.debug(f"Failed to parse: {response[:200]}")
            return self._create_fallback_profile()
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return self._create_fallback_profile()
    
    def _create_fallback_profile(self) -> SemanticProfile:
        """Create a low-confidence fallback profile"""
        return SemanticProfile(
            document_type='unknown',
            entities=[],
            time_reference=None,
            importance_level='low',
            recurrence_pattern=None,
            confidence_score=0.3,
            suggested_category='Uncategorized',
            reasoning='LLM analysis failed, using fallback profile'
        )
