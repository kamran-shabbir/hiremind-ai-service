"""Typed, validated settings loaded from environment / .env."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "hiremind-ai-service"
    environment: Literal["development", "test", "staging", "production"] = "development"
    port: int = 8000
    log_level: str = "INFO"

    internal_api_key: SecretStr | None = None

    llm_provider: Literal["fake", "openai", "gemini"] = "fake"
    llm_model: str = "fake-model"
    llm_api_key: SecretStr | None = None
    llm_timeout_seconds: float = Field(default=30, gt=0)

    max_upload_mb: int = Field(default=10, gt=0, le=100)


@lru_cache
def get_settings() -> Settings:
    return Settings()
