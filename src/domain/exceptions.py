"""
Custom exceptions for domain layer

Konsep: Custom exceptions untuk error handling yang lebih spesifik
Benefit: Easier debugging, dapat catch error secara spesifik
"""


class ContentCheckError(Exception):
    """Base exception for content checking operations"""
    pass


class APIConnectionError(ContentCheckError):
    """Raised when API connection fails"""
    pass


class APITimeoutError(ContentCheckError):
    """Raised when API request times out"""
    pass


class RateLimitError(ContentCheckError):
    """Raised when API rate limit is exceeded"""
    pass


class InvalidInputError(ContentCheckError):
    """Raised when input validation fails"""
    pass


class ParsingError(ContentCheckError):
    """Raised when response parsing fails"""
    pass