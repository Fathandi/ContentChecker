"""
Test fixtures and sample data

Konsep: DRY for tests
- Reusable test data
- Shared fixtures
"""

import pytest
from src.domain.entities import ContentCheck, CheckResult
from src.domain.enums import Classification, Severity


# Sample texts for testing
SAMPLE_TEXTS = {
    'safe': [
        "Hello, how are you?",
        "This is a nice day",
        "I love programming",
        "Python is awesome",
    ],
    'badword': [
        "This contains offensive language",
        "Inappropriate content here",
    ],
    'unclear': [
        "Hmm, maybe problematic?",
        "Not sure about this one",
    ]
}


# Sample API responses
SAMPLE_RESPONSES = {
    'safe': "safe\nThis text contains no inappropriate content.",
    'badword': "badword\nThis text contains offensive language and profanity.",
    'badword_severe': "badword\nThis is extremely offensive hate speech.",
    'unclear': "The content is somewhat ambiguous and unclear.",
    'error': "Error: Unable to process request"
}


# Pytest fixtures
@pytest.fixture
def safe_content():
    """Fixture for safe content"""
    return ContentCheck(text="Hello world")


@pytest.fixture
def badword_content():
    """Fixture for badword content"""
    return ContentCheck(text="Offensive text here")


@pytest.fixture
def safe_result():
    """Fixture for safe result"""
    return CheckResult(
        classification=Classification.SAFE,
        explanation="No issues detected",
        confidence=0.9
    )


@pytest.fixture
def badword_result():
    """Fixture for badword result"""
    return CheckResult(
        classification=Classification.BADWORD,
        explanation="Contains profanity",
        severity=Severity.MEDIUM,
        confidence=0.85
    )


@pytest.fixture
def error_result():
    """Fixture for error result"""
    return CheckResult(
        classification=Classification.ERROR,
        explanation="API connection failed",
        confidence=0.0
    )


@pytest.fixture
def mixed_results():
    """Fixture for mixed results"""
    return [
        CheckResult(Classification.SAFE, "ok"),
        CheckResult(Classification.SAFE, "ok"),
        CheckResult(Classification.BADWORD, "bad"),
        CheckResult(Classification.UNCLEAR, "unclear"),
        CheckResult(Classification.ERROR, "error"),
    ]