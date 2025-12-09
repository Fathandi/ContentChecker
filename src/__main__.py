"""
Main entry point for the application

Run with: python -m src

Konsep: Entry point
- Initialize infrastructure (logging, config)
- Start application
- Handle top-level errors
"""

import asyncio

import sys
import logging
from src.infrastructure.logging.logger import setup_logging
from src.infrastructure.config.settings import get_settings
from src.presentation.cli.interactive_checker import InteractiveChecker

# Initialize settings & logging
settings = get_settings()
setup_logging()
logger = logging.getLogger(__name__)


def main() -> None:
    """
    Main entry point
    
    Flow:
    1. Setup logging
    2. Log app info
    3. Create & run checker
    4. Handle errors gracefully
    """
    try:
        logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
        logger.info(f"Python version: {sys.version}")
        
        # Create interactive checker
        checker = InteractiveChecker()
        
        # Run async main loop
        asyncio.run(checker.run())
        
        logger.info("Application stopped successfully")
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n\n👋 Goodbye!")
        
    except Exception as e:
        logger.critical(f"Critical error: {e}", exc_info=True)
        print(f"\n❌ Critical error: {e}")
        print("Check logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()