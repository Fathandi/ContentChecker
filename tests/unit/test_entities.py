"""
Unit tests for domain entities

Konsep: Unit testing
- Test individual units (classes, functions)
- No external dependencies
- Fast & deterministic
"""

import pytest
from datetime import datetime
from src.domain.entities import ContentCheck, CheckResult, PerformanceMetrics
from src.domain.enums import Classification, Severity


class TestContentCheck:
    """Tests for ContentCheck entity"""
    
    def test_valid_content(self):
        """Test valid content validation"""
        content = ContentCheck(text="Hello world")
        assert content.is_valid()
    
    def test_empty_content_invalid(self):
        """Test empty content is invalid"""
        content = ContentCheck(text="")
        assert not content.is_valid()
    
    def test_whitespace_content_invalid(self):
        """Test whitespace-only content is invalid"""
        content = ContentCheck(text="   \n\t  ")
        assert not content.is_valid()
    
    def test_get_preview_short_text(self):
        """Test preview for short text"""
        content = ContentCheck(text="Short text")
        assert content.get_preview(50) == "Short text"
    
    def test_get_preview_long_text(self):
        """Test preview for long text"""
        long_text = "A" * 100
        content = ContentCheck(text=long_text)
        preview = content.get_preview(50)
        
        assert len(preview) == 53  # 50 + "..."
        assert preview.endswith("...")
    
    def test_timestamp_auto_generated(self):
        """Test timestamp is auto-generated"""
        content = ContentCheck(text="Test")
        assert isinstance(content.timestamp, datetime)


class TestCheckResult:
    """Tests for CheckResult entity"""
    
    def test_is_safe_true(self):
        """Test is_safe returns True for safe content"""
        result = CheckResult(
            classification=Classification.SAFE,
            explanation="No issues"
        )
        assert result.is_safe()
    
    def test_is_safe_false(self):
        """Test is_safe returns False for bad content"""
        result = CheckResult(
            classification=Classification.BADWORD,
            explanation="Contains profanity"
        )
        assert not result.is_safe()
    
    def test_is_error_true(self):
        """Test is_error returns True for error classification"""
        result = CheckResult(
            classification=Classification.ERROR,
            explanation="API failed"
        )
        assert result.is_error()
    
    def test_requires_review_unclear(self):
        """Test requires_review for unclear classification"""
        result = CheckResult(
            classification=Classification.UNCLEAR,
            explanation="Cannot determine"
        )
        assert result.requires_review()
    
    def test_requires_review_error(self):
        """Test requires_review for error classification"""
        result = CheckResult(
            classification=Classification.ERROR,
            explanation="Failed"
        )
        assert result.requires_review()
    
    def test_to_dict(self):
        """Test to_dict conversion"""
        result = CheckResult(
            classification=Classification.BADWORD,
            explanation="Test explanation",
            confidence=0.9,
            severity=Severity.HIGH
        )
        
        result_dict = result.to_dict()
        
        assert result_dict['classification'] == 'badword'
        assert result_dict['explanation'] == 'Test explanation'
        assert result_dict['confidence'] == 0.9
        assert result_dict['severity'] == 'high'
        assert result_dict['is_safe'] is False
        assert 'timestamp' in result_dict


class TestPerformanceMetrics:
    """Tests for PerformanceMetrics entity"""
    
    def test_from_results_empty(self):
        """Test metrics calculation with empty results"""
        metrics = PerformanceMetrics.from_results([])
        
        assert metrics.total_tests == 0
        assert metrics.badword_rate == 0.0
        assert metrics.safe_rate == 0.0
        assert metrics.get_accuracy() == 0.0
    
    def test_from_results_all_safe(self):
        """Test metrics with all safe results"""
        results = [
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.SAFE, "ok"),
        ]
        
        metrics = PerformanceMetrics.from_results(results)
        
        assert metrics.total_tests == 3
        assert metrics.safe_detected == 3
        assert metrics.badword_detected == 0
        assert metrics.safe_rate == 100.0
        assert metrics.badword_rate == 0.0
        assert metrics.get_accuracy() == 100.0
    
    def test_from_results_mixed(self):
        """Test metrics with mixed results"""
        results = [
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.BADWORD, "bad"),
            CheckResult(Classification.UNCLEAR, "unclear"),
            CheckResult(Classification.ERROR, "error"),
        ]
        
        metrics = PerformanceMetrics.from_results(results)
        
        assert metrics.total_tests == 5
        assert metrics.safe_detected == 2
        assert metrics.badword_detected == 1
        assert metrics.unclear_detected == 1
        assert metrics.errors == 1
        
        assert metrics.safe_rate == 40.0
        assert metrics.badword_rate == 20.0
        assert metrics.unclear_rate == 20.0
        assert metrics.error_rate == 20.0
        
        # Accuracy = (5 - 1 error) / 5 = 80%
        assert metrics.get_accuracy() == 80.0
    
    def test_to_dict(self):
        """Test to_dict conversion"""
        results = [
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.BADWORD, "bad"),
        ]
        
        metrics = PerformanceMetrics.from_results(results)
        metrics_dict = metrics.to_dict()
        
        assert 'total_tests' in metrics_dict
        assert 'badword_rate' in metrics_dict
        assert 'safe_rate' in metrics_dict
        assert 'accuracy' in metrics_dict
        
        # Check rounding
        assert isinstance(metrics_dict['badword_rate'], float)
        assert metrics_dict['badword_rate'] == 50.0