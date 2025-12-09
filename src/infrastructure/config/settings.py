"""
Application settings/configuration

Konsep: Centralized Configuration
- Semua config di satu tempat
- Type-safe dengan Pydantic
- Auto-load dari .env file
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings
    
    Konsep: Pydantic BaseSettings
    - Auto-load from environment variables
    - Type validation
    - Default values
    """
    
    # API Configuration
    POLLINATIONS_API_URL: str = "https://text.pollinations.ai"
    API_TIMEOUT: int = 15
    MAX_RETRIES: int = 3
    BASE_DELAY: int = 2
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # Application Settings
    APP_NAME: str = "Content Safety Checker"
    APP_VERSION: str = "1.0.0"
    TEST_DELAY: float = 0.5
    
    # Optional: Future API keys (contoh untuk scale ke OpenAI, etc)
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    
    class Config:
        """Pydantic config"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    
    Konsep: Singleton Pattern via lru_cache
    - Settings di-load sekali aja
    - Subsequent calls return cached instance
    - Efficient & consistent
    """
    return Settings()


# Convenience export
settings = get_settings()