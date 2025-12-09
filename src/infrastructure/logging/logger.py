"""
Logging configuration

Konsep: Structured Logging
- Consistent log format across app
- File + Console output
- Different log levels for different modules
"""

import logging
import sys
from pathlib import Path
from src.infrastructure.config.settings import get_settings

settings = get_settings()


def setup_logging() -> None:
    """
    Configure application logging
    
    Log Levels (dari paling verbose):
    - DEBUG: Detailed info for debugging
    - INFO: General info tentang app flow
    - WARNING: Warning messages (app masih jalan)
    - ERROR: Error messages (ada yang gagal)
    - CRITICAL: Critical errors (app mungkin crash)
    """
    
    # Create logs directory if not exists
    log_file = Path(settings.LOG_FILE)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure log format
    log_format = (
        '%(asctime)s - '
        '%(name)s - '
        '%(levelname)s - '
        '%(message)s'
    )
    
    # Date format
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Create formatters
    formatter = logging.Formatter(log_format, datefmt=date_format)
    
    # File handler (semua logs ke file)
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # File captures everything
    file_handler.setFormatter(formatter)
    
    # Console handler (hanya INFO ke atas)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, settings.LOG_LEVEL))
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Root captures all
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Set third-party loggers to WARNING (reduce noise)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    
    # Log initialization
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized - Level: {settings.LOG_LEVEL}")
    logger.info(f"Log file: {log_file.absolute()}")


def get_logger(name: str) -> logging.Logger:
    """
    Get logger for specific module
    
    Usage in other files:
        from src.infrastructure.logging.logger import get_logger
        logger = get_logger(__name__)
        logger.info("Hello")
    """
    return logging.getLogger(name)