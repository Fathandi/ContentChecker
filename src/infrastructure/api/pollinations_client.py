"""
Pollinations AI API Client

Konsep: Adapter Pattern
- Wraps external API (Pollinations)
- Implements IContentChecker interface
- Handles retries, rate limiting, errors
"""

import requests
import asyncio
import random
import logging
from typing import Optional
from src.domain.entities import ContentCheck, CheckResult
from src.domain.enums import Classification
from src.domain.exceptions import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError
)
from src.application.interfaces.content_checker import IContentChecker
from src.infrastructure.config.settings import get_settings
from .response_parser import PollinationsResponseParser

logger = logging.getLogger(__name__)
settings = get_settings()


class PollinationsClient(IContentChecker):
    """
    Client for Pollinations AI API
    
    Konsep: Resilient HTTP client
    - Automatic retries with exponential backoff
    - Rate limit handling
    - Timeout management
    - Comprehensive error handling
    """
    
    def __init__(self, parser: Optional[PollinationsResponseParser] = None):
        """
        Initialize client
        
        Args:
            parser: Response parser (injected for testing)
        """
        self.parser = parser or PollinationsResponseParser()
        self.base_url = settings.POLLINATIONS_API_URL
        self.timeout = settings.API_TIMEOUT
        self.max_retries = settings.MAX_RETRIES
        self.base_delay = settings.BASE_DELAY
        
        logger.info(f"Initialized PollinationsClient: {self.base_url}")
    
    async def check(self, content: ContentCheck) -> CheckResult:
        """
        Check content using Pollinations AI
        
        Flow:
        1. Build prompt
        2. Make request with retry logic
        3. Parse response
        4. Handle errors gracefully
        
        Args:
            content: ContentCheck entity
            
        Returns:
            CheckResult with classification
        """
        prompt = self._build_prompt(content.text)
        
        # Retry loop
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Attempt {attempt + 1}/{self.max_retries}")
                
                raw_response = await self._make_request(prompt, attempt)
                result = self.parser.parse(raw_response)
                
                logger.info(f"Check successful: {result.classification.value}")
                return result
                
            except RateLimitError as e:
                if attempt < self.max_retries - 1:
                    wait_time = self._calculate_backoff(attempt)
                    logger.warning(
                        f"Rate limited. Waiting {wait_time:.1f}s "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error("Max retries exceeded due to rate limiting")
                    return self._error_result("Rate limit exceeded after retries")
                    
            except APITimeoutError as e:
                if attempt < self.max_retries - 1:
                    wait_time = self._calculate_backoff(attempt)
                    logger.warning(
                        f"Timeout. Retrying in {wait_time:.1f}s "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error("Max retries exceeded due to timeout")
                    return self._error_result("Request timeout after retries")
                    
            except APIConnectionError as e:
                logger.error(f"Connection error: {e}")
                return self._error_result(f"Connection failed: {e}")
            
            except Exception as e:
                logger.error(f"Unexpected error: {e}", exc_info=True)
                return self._error_result(f"Unexpected error: {e}")
        
        return self._error_result("Max retries exceeded")
    
    async def _make_request(self, prompt: str, attempt: int) -> str:
        """
        Make HTTP request to API
        
        Konsep: Async HTTP with blocking call
        - requests library is blocking (synchronous)
        - We use run_in_executor to make it non-blocking
        
        Args:
            prompt: Prompt text for API
            attempt: Current attempt number (for timeout calculation)
            
        Returns:
            Raw response text
            
        Raises:
            APITimeoutError: If request times out
            RateLimitError: If rate limited (429)
            APIConnectionError: If other HTTP error
        """
        url = f"{self.base_url}/{requests.utils.quote(prompt)}"
        
        # Increase timeout with each retry
        timeout = self.timeout + (attempt * 5)
        
        logger.debug(f"Making request to: {url[:100]}... (timeout: {timeout}s)")
        
        try:
            # Run blocking request in executor (non-blocking)
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.get(url, timeout=timeout)
            )
            
            # Check status code
            if response.status_code == 200:
                logger.debug("Request successful")
                return response.text.strip()
            elif response.status_code == 429:
                logger.warning("Rate limit hit (429)")
                raise RateLimitError("API rate limit exceeded")
            else:
                error_msg = f"HTTP {response.status_code}"
                logger.error(f"API error: {error_msg}")
                raise APIConnectionError(error_msg)
                
        except requests.exceptions.Timeout:
            logger.warning(f"Request timeout after {timeout}s")
            raise APITimeoutError(f"Request timeout ({timeout}s)")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request exception: {e}")
            raise APIConnectionError(f"Request failed: {e}")
    
    def _build_prompt(self, text: str) -> str:
        """
        Build prompt for API
        
        Konsep: Prompt Engineering
        - Clear instructions
        - Structured output format
        - Examples (implicit)
        
        TODO: Bisa improve dengan few-shot examples
        """
        return f"""Analyze this text for inappropriate content (bad words, profanity, racism, bullying, or offensive language).

Text: "{text}"

Instructions:
- Start your response with either "badword" or "safe"
- If badword: explain why in 1-2 sentences
- If safe: explain why in 1 sentence

Your analysis:"""
    
    def _calculate_backoff(self, attempt: int) -> float:
        """
        Calculate exponential backoff with jitter
        
        Konsep: Exponential Backoff
        - First retry: ~2s
        - Second retry: ~4s
        - Third retry: ~8s
        - Jitter: random delay to prevent thundering herd
        
        Args:
            attempt: Current attempt number (0-indexed)
            
        Returns:
            Delay in seconds
        """
        exponential = self.base_delay * (2 ** attempt)
        jitter = random.uniform(0, 1)
        return exponential + jitter
    
    def _error_result(self, message: str) -> CheckResult:
        """
        Create error result
        
        Konsep: Graceful degradation
        - Don't crash the app
        - Return error result instead
        - Let caller decide what to do
        """
        return CheckResult(
            classification=Classification.ERROR,
            explanation=message,
            confidence=0.0
        )