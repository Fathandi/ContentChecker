"""
Domain entities representing core business objects

Konsep: Entities = Data + Behavior yang relevan
Benefit: Data validation, business logic di satu tempat
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from .enums import Classification, Severity


@dataclass
class ContentCheck:
    """
    Input entity for content checking
    
    Konsep: Encapsulate input data dengan validation
    """
    text: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)
    
    def is_valid(self) -> bool:
        """
        Validate content
        
        Business rule: Text tidak boleh empty atau whitespace only
        """
        return bool(self.text and self.text.strip())
    
    def get_preview(self, max_length: int = 50) -> str:
        """Get text preview for logging"""
        text = self.text.strip()
        if len(text) <= max_length:
            return text
        return f"{text[:max_length]}..."


@dataclass
class CheckResult:
    """
    Result entity from content check
    
    Konsep: Immutable result object (readonly setelah dibuat)
    """
    classification: Classification
    explanation: str
    confidence: Optional[float] = None
    severity: Optional[Severity] = None
    timestamp: datetime = field(default_factory=datetime.now)
    raw_response: Optional[str] = None
    
    def is_safe(self) -> bool:
        """Check if content is safe"""
        return self.classification == Classification.SAFE
    
    def is_error(self) -> bool:
        """Check if result is an error"""
        return self.classification == Classification.ERROR
    
    def requires_review(self) -> bool:
        """Check if result needs human review"""
        return self.classification in [Classification.UNCLEAR, Classification.ERROR]
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "classification": self.classification.value,
            "explanation": self.explanation,
            "confidence": self.confidence,
            "severity": self.severity.value if self.severity else None,
            "timestamp": self.timestamp.isoformat(),
            "is_safe": self.is_safe()
        }


@dataclass
class PerformanceMetrics:
    """
    Performance metrics entity
    
    Konsep: Aggregated data dari multiple results
    """
    total_tests: int
    badword_detected: int
    safe_detected: int
    unclear_detected: int
    errors: int
    badword_rate: float
    safe_rate: float
    unclear_rate: float
    error_rate: float
    
    @classmethod
    def from_results(cls, results: List[CheckResult]) -> 'PerformanceMetrics':
        """
        Calculate metrics from list of results
        
        Konsep: Factory method untuk create object dari data lain
        """
        total = len(results)
        
        if total == 0:
            return cls(
                total_tests=0,
                badword_detected=0,
                safe_detected=0,
                unclear_detected=0,
                errors=0,
                badword_rate=0.0,
                safe_rate=0.0,
                unclear_rate=0.0,
                error_rate=0.0
            )
        
        badword = sum(1 for r in results if r.classification == Classification.BADWORD)
        safe = sum(1 for r in results if r.classification == Classification.SAFE)
        unclear = sum(1 for r in results if r.classification == Classification.UNCLEAR)
        errors = sum(1 for r in results if r.classification == Classification.ERROR)
        
        return cls(
            total_tests=total,
            badword_detected=badword,
            safe_detected=safe,
            unclear_detected=unclear,
            errors=errors,
            badword_rate=(badword / total * 100),
            safe_rate=(safe / total * 100),
            unclear_rate=(unclear / total * 100),
            error_rate=(errors / total * 100)
        )
    
    def get_accuracy(self) -> float:
        """
        Get overall accuracy (non-error rate)
        
        Business rule: Accuracy = (total - errors) / total
        """
        if self.total_tests == 0:
            return 0.0
        return ((self.total_tests - self.errors) / self.total_tests) * 100
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "total_tests": self.total_tests,
            "badword_detected": self.badword_detected,
            "safe_detected": self.safe_detected,
            "unclear_detected": self.unclear_detected,
            "errors": self.errors,
            "badword_rate": round(self.badword_rate, 2),
            "safe_rate": round(self.safe_rate, 2),
            "unclear_rate": round(self.unclear_rate, 2),
            "error_rate": round(self.error_rate, 2),
            "accuracy": round(self.get_accuracy(), 2)
        }