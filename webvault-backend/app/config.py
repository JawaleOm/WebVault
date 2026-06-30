"""Application configuration from environment variables."""

from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    # App
    app_name: str = "WebVault"
    app_env: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = (
        "postgresql+asyncpg://webvault:webvault_secret@localhost:5432/webvault"
    )
    database_url_sync: str = (
        "postgresql://webvault:webvault_secret@localhost:5432/webvault"
    )

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # Meilisearch
    meilisearch_url: str = "http://localhost:7700"
    meili_master_key: str = "webvault_meili_key"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"

    # JWT
    jwt_secret: str = "super-secret-jwt-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # CORS
    cors_origins: str = "http://localhost:3000"

    # Storage
    upload_dir: str = "./uploads"
    export_dir: str = "./exports"
    max_upload_size_mb: int = 50

    # Rate Limiting
    rate_limit_per_minute: int = 60

    # Crawl Defaults
    default_crawl_depth: int = 3
    default_max_pages: int = 500
    default_user_agent: str = "WebVaultBot/1.0"
    crawl_delay_seconds: float = 1.0

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
