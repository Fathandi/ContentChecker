"""
Interfaces (Ports) for content checking

Konsep: Dependency Inversion Principle (SOLID)
- High-level modules (use cases) ga depend on low-level modules (API client)
- Both depend on abstractions (interfaces)

Benefit:
- Easy to swap implementations (ganti API provider tanpa ubah use case)
- Easy to test (mock the interface)
- Loose coupling
"""

from abc import ABC, abstractmethod
from src.domain.entities import ContentCheck, CheckResult


class IContentChecker(ABC):
    """
    Interface for content checking implementations
    
    Implementasi bisa:
    - PollinationsClient
    - OpenAIClient
    - LocalMLModel
    - MockClient (untuk testing)
    """
    
    @abstractmethod
    async def check(self, content: ContentCheck) -> CheckResult:
        """
        Check content safety
        
        Args:
            content: ContentCheck object to analyze
            
        Returns:
            CheckResult with classification
            
        Raises:
            ContentCheckError: If check fails
        """
        pass


class IResponseParser(ABC):
    """
    Interface for parsing API responses
    
    Konsep: Strategy Pattern
    - Different parsers for different API response formats
    """
    
    @abstractmethod
    def parse(self, raw_response: str) -> CheckResult:
        """
        Parse raw API response to CheckResult
        
        Args:
            raw_response: Raw text response from API
            
        Returns:
            Parsed CheckResult
            
        Raises:
            ParsingError: If parsing fails
        """
        pass