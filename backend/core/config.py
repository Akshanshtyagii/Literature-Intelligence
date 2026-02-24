from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, loaded from environment variables and .env."""
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Core service config
    app_name: str = Field(default="Literature Intelligence API", env="APP_NAME")
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")

    # Networking
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")

    # CORS / frontend
    allowed_origins: str = Field(
        default="*",
        env="ALLOWED_ORIGINS",
        description="Comma-separated list of allowed CORS origins",
    )

    # Existing pipeline configuration
    pubmed_email: str = Field(default="user@example.com", env="PUBMED_EMAIL")
    pubmed_api_key: Optional[str] = Field(default=None, env="PUBMED_API_KEY")
    verify_ssl: bool = Field(default=False, env="VERIFY_SSL")

    chroma_persist_dir: str = Field(default="./chroma_db", env="CHROMA_PERSIST_DIR")
    embedding_model: str = Field(
        default="pritamdeka/BioBERT-mnli-snli-scinli-scitail-mednli-stsb",
        env="EMBEDDING_MODEL",
    )


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()

