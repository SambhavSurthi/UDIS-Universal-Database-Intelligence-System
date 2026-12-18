"""Application settings loaded from UDIS_* environment variables (AGENTS.md §8).

Secrets are never read from files committed to the repo; production deployments
inject them through the environment or a secret manager.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Platform configuration. Field names map to UDIS_* env vars (case-insensitive)."""

    model_config = SettingsConfigDict(env_prefix="UDIS_", env_file=".env", extra="ignore")

    env: str = "dev"
    log_level: str = "info"

    # Platform metadata store (AGENTS.md §8)
    db_url: str = "postgresql+asyncpg://udis:udis@127.0.0.1:5432/udis"

    # LLM provider configuration (used from P4; adapter ids reserved now)
    llm_provider: str = "fake"
    llm_model: str = "fake-1"

    # Signed-token passthrough auth (PRD §11.1)
    auth_jwt_algorithm: str = "HS256"
    auth_jwt_secret: str = "change-me"
    auth_jwt_public_key: str = ""
    auth_jwt_issuer: str = "udis"
    auth_jwt_audience: str = "udis"

    # Dev-mode API keys: JSON map of key -> {user_id, roles, project_id}
    dev_api_keys_json: str = "{}"

    # Optional telemetry export (opt-in, unused until observability lands)
    otlp_endpoint: str = ""

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
