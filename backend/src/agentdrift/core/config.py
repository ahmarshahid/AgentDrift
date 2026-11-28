"""Application configuration loaded via Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "AgentDrift"
    app_env: Literal["development", "testing", "staging", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"

    # Security
    secret_key: str = Field(default="dev-only-secret-key-change-in-production")
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "agentdrift"
    postgres_password: str = "agentdrift_dev_password"
    postgres_db: str = "agentdrift"
    database_url: str = (
        "postgresql+asyncpg://agentdrift:agentdrift_dev_password@localhost:5432/agentdrift"
    )
    database_url_sync: str = (
        "postgresql+psycopg://agentdrift:agentdrift_dev_password@localhost:5432/agentdrift"
    )

    # Redis & Celery
    redis_host: str = "localhost"
    redis_port: int = 6380
    redis_db: int = 0
    redis_url: str = "redis://localhost:6380/0"
    celery_broker_url: str = "redis://localhost:6380/1"
    celery_result_backend: str = "redis://localhost:6380/2"

    # LLM Provider
    openai_api_key: str = ""
    openai_api_base: str = "https://api.openai.com/v1"
    default_llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # Coral Protocol
    coral_enabled: bool = False
    coral_server_url: str = "http://localhost:5555"
    coral_session_id: str = "agentdrift-monitoring"

    # OpenTelemetry
    otel_enabled: bool = True
    otel_service_name: str = "agentdrift"
    otel_exporter_otlp_endpoint: str = ""

    # Detection thresholds
    drift_ewma_alpha: float = 0.3
    drift_cusum_threshold: float = 4.0
    drift_js_threshold: float = 0.25


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
