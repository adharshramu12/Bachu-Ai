"""Typed application configuration.

All runtime configuration flows through :class:`Settings`, parsed once from the
environment (and an optional local ``.env``). Nothing in the codebase should
read ``os.environ`` directly — import :func:`get_settings` instead.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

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

    # --- Database ---------------------------------------------------------
    # Local SQLite by default (zero-setup, unlimited). For production point this
    # at Supabase/Postgres: postgresql+asyncpg://... — see .env.example.
    database_url: str = "sqlite+aiosqlite:///./bachu.db"
    # Seconds to wait when opening a DB connection before giving up. Keeps
    # readiness probes responsive when Postgres is down or misconfigured.
    db_connect_timeout_seconds: float = 5.0

    # --- Networking -------------------------------------------------------
    web_app_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000"]
    )

    # --- Supabase ---------------------------------------------------------
    supabase_url: str | None = None
    supabase_anon_key: str | None = None
    supabase_service_role_key: str | None = None

    # --- Redis (event bus / pub-sub; optional — falls back to in-memory) --
    redis_url: str | None = None

    # --- AI provider (pluggable, local-first) ----------------------------
    # Which model backend the orchestrator uses. Default "ollama" runs fully
    # local and free; if Ollama isn't reachable the orchestrator falls back to a
    # deterministic MockProvider so a fresh clone always runs. Opt into a cloud
    # provider by setting AI_PROVIDER + the matching API key below.
    ai_provider: Literal[
        "ollama", "openai", "nvidia", "openrouter", "anthropic", "cerebras", "mock"
    ] = "ollama"
    # Override the per-provider default model (e.g. "qwen2.5", "gpt-4o-mini").
    ai_model: str | None = None
    ai_temperature: float = 0.6
    ai_max_tokens: int = 1200
    ai_timeout_seconds: float = 120.0

    # Ollama — local, no key. Pull a model first: `ollama pull llama3.1`.
    ollama_base_url: str = "http://localhost:11434/v1"

    # OpenAI
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"

    # NVIDIA NIM (build.nvidia.com) — generous free tier, OpenAI-compatible.
    nvidia_api_key: str | None = None
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"

    # OpenRouter — one key, many models (incl. free ones).
    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Anthropic (Claude) — native Messages API.
    anthropic_api_key: str | None = None
    anthropic_base_url: str = "https://api.anthropic.com/v1"

    # Cerebras (Gemma) — OpenAI-compatible.
    cerebras_api_key: str | None = None
    cerebras_model: str = "gemma-4-31b"
    cerebras_base_url: str = "https://api.cerebras.ai/v1"
    cerebras_timeout_seconds: float = 60.0

    # --- Live web research (grounds agents in current, cited facts) -------
    # Free stack (DuckDuckGo + Wikipedia + trafilatura); no API key. Fails
    # gracefully — a mission still runs if the web is unavailable.
    web_research_enabled: bool = True
    web_research_max_results: int = 20
    web_research_fetch_pages: int = 6
    # Search-engine call budget: the multi-engine backend needs real headroom.
    web_research_timeout_seconds: float = 20.0
    # Per-request budget for the lighter Wikipedia/page-fetch calls.
    web_research_fetch_timeout_seconds: float = 6.0

    # --- Knowledge Router: role-specific sources beyond general web/wikipedia --
    # Each department only sees the sources appropriate to its domain (see
    # app.services.knowledge.router.ROLE_SOURCES). All free, no API key.
    knowledge_arxiv_enabled: bool = True
    knowledge_arxiv_max_results: int = 4
    knowledge_github_enabled: bool = True
    knowledge_github_max_results: int = 4
    knowledge_hackernews_enabled: bool = True
    knowledge_hackernews_max_results: int = 4

    @property
    def ai_live(self) -> bool:
        """True when a real (non-mock) provider is selected."""
        return self.ai_provider != "mock"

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
