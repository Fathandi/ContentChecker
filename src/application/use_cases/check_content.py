from typing import Protocol
from src.domain.entities import ContentCheck, CheckResult
from src.domain.exceptions import InvalidInputError
from src.application.interfaces.content_checker import IContentChecker
import logging

logger = logging.getLogger(__name__)


class CheckContentUseCase:
    """Use case for checking content safety"""

    def __init__(self, checker: IContentChecker):
        self.checker = checker

    async def execute(self, text: str) -> CheckResult:
        """
        Execute content check

        Args:
            text: Text content to check

        Returns:
            CheckResult with classification

        Raises:
            InvalidInputError: If input is invalid
        """
        # Validate input
        content = ContentCheck(text=text)
        if not content.is_valid():
            logger.error("Invalid input: empty or whitespace only")
            raise InvalidInputError("Text cannot be empty")

        # Execute check
        logger.info(f"Checking content: {text[:50]}...")
        result = await self.checker.check(content)
        logger.info(f"Result: {result.classification}")

        return result
