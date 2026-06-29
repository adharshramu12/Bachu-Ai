"""Typed application configuration.

All runtime configuration flows through :class:`Settings`, parsed once from the
environment (and an optional local ``.env``). Nothing in the codebase should
read ``os.environ`` directly — import :func:`get_settings` instead.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["local", "dev", "prod"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Service identity -------------------------------------------------
    service_name: str = "bachu-api"
    version: str = "0.1.0"
    environment: Environment = "local"

    # --- Logging ----------------------------------------------------------
    log_level: str = "INFO"
    log_format: Literal["console", "json"] = "console"

    # --- Database (Supabase Postgres — the ONLY database) -----------------
    # Async SQLAlchemy URL (postgresql+asyncpg://...). See .env.example.
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/bachu"

    # --- Networking -------------------------------------------------------
    web_app_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # --- Supabase ---------------------------------------------------------
    supabase_url: str | None = None
    supabase_anon_key: str | None = None
    supabase_service_role_key: str | None = None

    # --- Redis (event bus / pub-sub; optional — falls back to in-memory) --
    redis_url: str | None = None

    # --- Cerebras / Gemma (primary AI runtime) ---------------------------
    # When cerebras_api_key is unset, the orchestrator uses a deterministic
    # MockProvider so the full flow still runs and demos offline.
    cerebras_api_key: str | None = None
    cerebras_model: str = "gemma-4-31b"
    cerebras_base_url: str = "https://api.cerebras.ai/v1"
    cerebras_timeout_seconds: float = 60.0

    @property
    def ai_live(self) -> bool:
        """True when a real Cerebras key is configured."""
        return bool(self.cerebras_api_key)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_csv(cls, value: object) -> object:
        """Allow CORS_ORIGINS to be a comma-separated string in the env."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_prod(self) -> bool:
        return self.environment == "prod"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings singleton."""
    return Settings()
