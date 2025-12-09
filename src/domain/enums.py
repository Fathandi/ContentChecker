"""
Domain enumerations for content classification

Konsep: Enum memastikan values yang valid & type-safe
Benefit: Autocomplete di IDE, prevent typos, easier refactoring
"""

from enum import Enum


class Classification(str, Enum):
    """Content classification types"""
    BADWORD = "badword"
    SAFE = "safe"
    UNCLEAR = "unclear"
    ERROR = "error"
    
    def __str__(self) -> str:
        return self.value
    
    @property
    def emoji(self) -> str:
        """Get emoji representation"""
        emoji_map = {
            self.BADWORD: "🔴",
            self.SAFE: "🟢",
            self.UNCLEAR: "⚠️",
            self.ERROR: "❌"
        }
        return emoji_map.get(self, "❓")


class Severity(str, Enum):
    """Severity levels for inappropriate content"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
    def __str__(self) -> str:
        return self.value