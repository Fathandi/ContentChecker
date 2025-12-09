"""
Response parser for Pollinations AI API

Konsep: Strategy Pattern
- Different parsers for different API formats
- Implements IResponseParser interface
"""

import logging
from src.domain.entities import CheckResult
from src.domain.enums import Classification, Severity
from src.domain.exceptions import ParsingError
from src.application.interfaces.content_checker import IResponseParser

logger = logging.getLogger(__name__)


class PollinationsResponseParser(IResponseParser):
    """
    Parser for Pollinations AI API responses
    
    Expected format:
    - Line 1: "badword" or "safe"
    - Rest: Explanation
    """
    
    def parse(self, raw_response: str) -> CheckResult:
        """
        Parse API response to CheckResult
        
        Args:
            raw_response: Raw text from API
            
        Returns:
            CheckResult object
            
        Raises:
            ParsingError: If response format is invalid
        """
        if not raw_response:
            logger.error("Empty response from API")
            raise ParsingError("Empty response received")
        
        try:
            # Normalize response
            response_lower = raw_response.lower().strip()
            
            # Detect classification
            classification = self._detect_classification(response_lower)
            
            # Extract explanation
            explanation = self._extract_explanation(raw_response)
            
            # Detect severity (untuk badword)
            severity = None
            if classification == Classification.BADWORD:
                severity = self._detect_severity(raw_response)
            
            # Estimate confidence (simple heuristic)
            confidence = self._estimate_confidence(raw_response, classification)
            
            result = CheckResult(
                classification=classification,
                explanation=explanation,
                severity=severity,
                confidence=confidence,
                raw_response=raw_response
            )
            
            logger.debug(f"Parsed result: {classification.value}")
            return result
            
        except Exception as e:
            logger.error(f"Parsing error: {e}", exc_info=True)
            raise ParsingError(f"Failed to parse response: {e}")
    
    def _detect_classification(self, response_lower: str) -> Classification:
        """Detect classification from response"""
        if response_lower.startswith('badword'):
            return Classification.BADWORD
        elif response_lower.startswith('safe'):
            return Classification.SAFE
        else:
            logger.warning(f"Unclear classification in response: {response_lower[:50]}")
            return Classification.UNCLEAR
    
    def _extract_explanation(self, raw_response: str) -> str:
        """Extract explanation from response"""
        lines = raw_response.split('\n', 1)
        
        if len(lines) > 1:
            explanation = lines[1].strip()
        else:
            explanation = raw_response.strip()
        
        # Fallback jika explanation kosong
        if not explanation:
            explanation = "No explanation provided"
        
        return explanation
    
    def _detect_severity(self, text: str) -> Severity:
        """
        Detect severity from explanation text
        
        Konsep: Keyword-based heuristic
        - Bisa diganti dengan ML model nanti
        """
        text_lower = text.lower()
        
        # Critical keywords
        critical_keywords = ['extremely', 'severe', 'explicit', 'very offensive', 'hate speech']
        if any(keyword in text_lower for keyword in critical_keywords):
            return Severity.CRITICAL
        
        # High severity keywords
        high_keywords = ['highly', 'strong', 'serious', 'racist', 'discrimination']
        if any(keyword in text_lower for keyword in high_keywords):
            return Severity.HIGH
        
        # Medium severity keywords
        medium_keywords = ['moderate', 'offensive', 'inappropriate', 'rude']
        if any(keyword in text_lower for keyword in medium_keywords):
            return Severity.MEDIUM
        
        # Default to low
        return Severity.LOW
    
    def _estimate_confidence(self, text: str, classification: Classification) -> float:
        """
        Estimate confidence score (0.0 - 1.0)
        
        Konsep: Simple heuristic based on response characteristics
        TODO: Bisa diganti dengan ML-based confidence
        """
        text_lower = text.lower()
        
        # High confidence indicators
        high_confidence_words = ['clearly', 'definitely', 'obviously', 'certainly']
        if any(word in text_lower for word in high_confidence_words):
            return 0.9
        
        # Medium confidence
        medium_confidence_words = ['appears', 'seems', 'likely', 'probably']
        if any(word in text_lower for word in medium_confidence_words):
            return 0.7
        
        # Low confidence indicators
        low_confidence_words = ['unclear', 'might', 'could be', 'possibly', 'maybe']
        if any(word in text_lower for word in low_confidence_words):
            return 0.5
        
        # Default confidence based on classification
        if classification == Classification.UNCLEAR:
            return 0.3
        
        return 0.8  # Default moderate-high confidence