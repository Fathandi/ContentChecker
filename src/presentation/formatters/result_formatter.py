"""
Result formatters for display

Konsep: Presentation Layer
- Separate formatting logic from business logic
- Different formatters for different outputs (CLI, JSON, HTML, etc)
"""

from src.domain.entities import CheckResult, PerformanceMetrics
from src.domain.enums import Classification, Severity


class ResultFormatter:
    """
    Format results for CLI display
    
    Konsep: Single Responsibility
    - Only responsible for formatting
    - No business logic
    """
    
    @staticmethod
    def format_result(result: CheckResult) -> str:
        """
        Format single check result for display
        
        Args:
            result: CheckResult to format
            
        Returns:
            Formatted string for display
        """
        # Get emoji from classification
        emoji = result.classification.emoji
        title = result.classification.value.upper().replace("_", " ")
        
        # Build output
        lines = []
        lines.append(f"{emoji} {title}")
        lines.append(result.explanation)
        
        # Add severity if present
        if result.severity:
            lines.append(f"Severity: {result.severity.value.upper()}")
        
        # Add confidence if present
        if result.confidence is not None:
            confidence_pct = result.confidence * 100
            lines.append(f"Confidence: {confidence_pct:.1f}%")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_metrics(metrics: PerformanceMetrics) -> str:
        """
        Format performance metrics for display
        
        Args:
            metrics: PerformanceMetrics to format
            
        Returns:
            Formatted string for display
        """
        lines = []
        lines.append("\n📊 PERFORMANCE METRICS")
        lines.append("=" * 60)
        lines.append(f"Total tests: {metrics.total_tests}")
        lines.append(f"Accuracy: {metrics.get_accuracy():.1f}%")
        lines.append("")
        lines.append("Classification breakdown:")
        lines.append(f"  • Bad words detected: {metrics.badword_detected} ({metrics.badword_rate:.1f}%)")
        lines.append(f"  • Safe content: {metrics.safe_detected} ({metrics.safe_rate:.1f}%)")
        lines.append(f"  • Unclear: {metrics.unclear_detected} ({metrics.unclear_rate:.1f}%)")
        lines.append(f"  • Errors: {metrics.errors} ({metrics.error_rate:.1f}%)")
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    @staticmethod
    def format_header() -> str:
        """Format application header"""
        lines = []
        lines.append("=" * 60)
        lines.append("🔍 CONTENT SAFETY CHECKER - INTERACTIVE MODE")
        lines.append("=" * 60)
        lines.append("Commands:")
        lines.append("  • Type text to check")
        lines.append("  • Type 'exit', 'quit', or 'q' to quit")
        lines.append("=" * 60)
        return "\n".join(lines)
    
    @staticmethod
    def format_test_header(count: int) -> str:
        """Format test header"""
        return f"\n[Test #{count}]"
    
    @staticmethod
    def format_separator() -> str:
        """Format separator line"""
        return "=" * 60


class JSONFormatter:
    """
    Format results as JSON (untuk API/export)
    
    TODO: Implement ini kalau butuh JSON output
    """
    
    @staticmethod
    def format_result(result: CheckResult) -> dict:
        """Format result as JSON dict"""
        return result.to_dict()
    
    @staticmethod
    def format_metrics(metrics: PerformanceMetrics) -> dict:
        """Format metrics as JSON dict"""
        return metrics.to_dict()