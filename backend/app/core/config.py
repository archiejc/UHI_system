"""
UHI System Configuration Module.

This module provides centralized configuration management using Pydantic Settings.
All sensitive values are loaded from environment variables with sensible defaults.
"""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        API_HOST: Backend API host address
        API_PORT: Backend API port
        OPENAI_API_KEY: OpenAI API key for LLM services
        LM_STUDIO_ENDPOINT: Local LM Studio endpoint URL
        MODEL_NAME: Default LLM model name
        LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR)
        ENVIRONMENT: Environment name (development, production)
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    # API Configuration
    API_HOST: str = Field(default="0.0.0.0", description="Backend API host")
    API_PORT: int = Field(default=8000, description="Backend API port")

    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = Field(
        default=None,
        description="OpenAI API key (from environment)"
    )
    LM_STUDIO_ENDPOINT: str = Field(
        default="http://localhost:1234/v1",
        description="LM Studio endpoint URL"
    )
    MODEL_NAME: str = Field(
        default="gpt-4",
        description="Default LLM model name"
    )

    # Logging Configuration
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level"
    )

    # Environment
    ENVIRONMENT: str = Field(
        default="development",
        description="Application environment"
    )

    # CORS Configuration
    CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins"
    )

    # Data Configuration
    DATA_DIR: str = Field(
        default="backend/data",
        description="Data directory path"
    )
    EXPERIMENTS_DIR: str = Field(
        default="backend/experiments",
        description="Experiments output directory"
    )

    # Model Configuration
    MODEL_PATH: str = Field(
        default="backend/saved_models",
        description="Saved models directory"
    )

    # Feature Validation Ranges (for input validation)
    BCR_RANGE: tuple[float, float] = Field(default=(0, 1), description="Building Coverage Ratio range")
    FAR_RANGE: tuple[float, float] = Field(default=(0, 10), description="Floor Area Ratio range")
    BH_RANGE: tuple[float, float] = Field(default=(0, 200), description="Building Height range (meters)")
    TCR_RANGE: tuple[float, float] = Field(default=(0, 1), description="Tree Coverage Ratio range")
    WCR_RANGE: tuple[float, float] = Field(default=(0, 1), description="Water Coverage Ratio range")


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Returns:
        Settings: Cached application settings

    Example:
        >>> settings = get_settings()
        >>> print(settings.API_PORT)
        8000
    """
    return Settings()


# Export settings instance for easy import
settings = get_settings()
