from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/ai_ops_hub"
    openai_api_key: str | None = None
    # Backward-compatible names from the initial project version.
    openai_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    # Production-facing model routing configuration.
    default_chat_model: str = "gpt-4.1-mini"
    default_reasoning_model: str = "gpt-4.1-mini"
    default_classification_model: str = "gpt-4.1-mini"
    default_extraction_model: str = "gpt-4.1-mini"
    default_embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    max_context_messages: int = 20
    cache_enabled: bool = True
    token_cost_enabled: bool = True
    upload_dir: Path = Path("./uploads")
    analysis_output_dir: Path = Path("./analysis_outputs")
    cors_origins: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def has_openai_key(self) -> bool:
        return bool(self.openai_api_key)


@lru_cache
def get_settings() -> Settings:
    loaded = Settings()
    loaded.upload_dir.mkdir(parents=True, exist_ok=True)
    loaded.analysis_output_dir.mkdir(parents=True, exist_ok=True)
    return loaded


settings = get_settings()
