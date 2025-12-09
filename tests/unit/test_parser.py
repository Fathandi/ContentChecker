"""
Unit tests for response parser

Konsep: Testing parsing logic in isolation
"""

import pytest
from src.infrastructure.api.response_parser import PollinationsResponseParser
from src.domain.enums import Classification, Severity
from src.domain.exceptions import ParsingError


class TestPollinationsResponseParser:
    """Tests for PollinationsResponseParser"""
    
    @pytest.fixture
    def parser(self):
        """Create parser instance"""
        return PollinationsResponseParser()
    
    def test_parse_badword_response(self, parser):
        """Test parsing badword response"""
        response = "badword\nThis text contains offensive language"
        result = parser.parse(response)
        
        assert result.classification == Classification.BADWORD
        assert "offensive" in result.explanation.lower()
        assert result.severity is not None
    
    def test_parse_safe_response(self, parser):
        """Test parsing safe response"""
        response = "safe\nNo issues detected in this text"
        result = parser.parse(response)
        
        assert result.classification == Classification.SAFE
        assert result.is_safe()
        assert result.severity is None
    
    def test_parse_unclear_response(self, parser):
        """Test parsing unclear/ambiguous response"""
        response = "maybe something weird here"
        result = parser.parse(response)
        
        assert result.classification == Classification.UNCLEAR
    
    def test_parse_single_line_response(self, parser):
        """Test parsing single-line response"""
        response = "safe"
        result = parser.parse(response)
        
        assert result.classification == Classification.SAFE
        assert result.explanation == "No explanation provided"
    
    def test_parse_empty_response_raises_error(self, parser):
        """Test parsing empty response raises error"""
        with pytest.raises(ParsingError):
            parser.parse("")
    
    def test_parse_none_response_raises_error(self, parser):
        """Test parsing None raises error"""
        with pytest.raises(ParsingError):
            parser.parse(None)
    
    def test_detect_severity_critical(self, parser):
        """Test detecting critical severity"""
        response = "badword\nThis contains extremely offensive hate speech"
        result = parser.parse(response)
        
        assert result.severity == Severity.CRITICAL
    
    def test_detect_severity_high(self, parser):
        """Test detecting high severity"""
        response = "badword\nHighly racist content detected"
        result = parser.parse(response)
        
        assert result.severity == Severity.HIGH
    
    def test_detect_severity_medium(self, parser):
        """Test detecting medium severity"""
        response = "badword\nModerate profanity found"
        result = parser.parse(response)
        
        assert result.severity == Severity.MEDIUM
    
    def test_detect_severity_low(self, parser):
        """Test detecting low severity"""
        response = "badword\nMild inappropriate language"
        result = parser.parse(response)
        
        assert result.severity == Severity.LOW
    
    def test_confidence_estimation_high(self, parser):
        """Test confidence estimation for clear responses"""
        response = "badword\nThis is clearly offensive content"
        result = parser.parse(response)
        
        assert result.confidence >= 0.8
    
    def test_confidence_estimation_medium(self, parser):
        """Test confidence estimation for probable responses"""
        response = "badword\nThis appears to be inappropriate"
        result = parser.parse(response)
        
        assert 0.6 <= result.confidence < 0.8
    
    def test_confidence_estimation_low(self, parser):
        """Test confidence estimation for unclear responses"""
        response = "badword\nThis might be problematic"
        result = parser.parse(response)
        
        assert result.confidence < 0.6
    
    def test_raw_response_preserved(self, parser):
        """Test that raw response is preserved"""
        response = "safe\nGood content"
        result = parser.parse(response)
        
        assert result.raw_response == response