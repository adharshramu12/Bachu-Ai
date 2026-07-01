"""Runtime AI provider configuration — set from the in-app Settings screen.

The selected provider, model, and API keys are stored in a local JSON file in the
user-data dir (next to the SQLite database) so they persist across restarts and
never leave the machine. These overrides take precedence over environment vars,
which remain the fallback (and the way to configure headless/CI runs).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.core.logging import get_logger
from app.core.paths import user_data_dir

logger = get_logger("ai.runtime")

_CONFIG_FILE = "ai_config.json"


@dataclass(frozen=True)
class ProviderMeta:
    id: str
    label: str
    requires_key: bool
    default_model: str
    notes: str


# The provider catalog shown in the UI. Order = display order.
PROVIDER_CATALOG: tuple[ProviderMeta, ...] = (
    ProviderMeta(
        "ollama",
        "Ollama (local)",
        False,
        "llama3.1",
        "Free and fully local. Install Ollama and run `ollama pull llama3.1`.",
    ),
    ProviderMeta(
        "nvidia",
        "NVIDIA NIM",
        True,
        "meta/llama-3.1-8b-instruct",
        "Generous free tier - get a key at build.nvidia.com.",
    ),
    ProviderMeta(
        "openrouter",
        "OpenRouter",
        True,
        "meta-llama/llama-3.1-8b-instruct",
        "One key, many models (several free). openrouter.ai/keys.",
    ),
    ProviderMeta("openai", "OpenAI", True, "gpt-4o-mini", "Use your OpenAI API key."),
    ProviderMeta(
        "anthropic",
        "Anthropic (Claude)",
        True,
        "claude-3-5-haiku-latest",
        "Use your Anthropic API key.",
    ),
    ProviderMeta("cerebras", "Cerebras (Gemma)", True, "gemma-4-31b", "Fast Gemma inference."),
    ProviderMeta(
        "mock",
        "Demo (no AI)",
        False,
        "-",
        "Deterministic offline demo content - no model needed.",
    ),
)

PROVIDER_IDS = tuple(p.id for p in PROVIDER_CATALOG)
_BY_ID = {p.id: p for p in PROVIDER_CATALOG}


def provider_meta(provider_id: str) -> ProviderMeta | None:
    return _BY_ID.get(provider_id)


def _config_path() -> str:
    return str(user_data_dir() / _CONFIG_FILE)


def load_overrides() -> dict[str, Any]:
    """Read the saved overrides, or {} when nothing has been set yet."""
    try:
        with open(_config_path(), encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("ai_config_unreadable", error=str(exc))
        return {}


def save_overrides(overrides: dict[str, Any]) -> None:
    with open(_config_path(), "w", encoding="utf-8") as fh:
        json.dump(overrides, fh, indent=2)
    logger.info("ai_config_saved", provider=overrides.get("provider"))


def update_config(*, provider: str, model: str | None, api_key: str | None) -> dict[str, Any]:
    """Persist a provider selection (and optional model/key). Returns the new state."""
    overrides = load_overrides()
    overrides["provider"] = provider
    if model is not None:
        overrides["model"] = model.strip() or None
    if api_key:
        keys = dict(overrides.get("keys", {}))
        keys[provider] = api_key.strip()
        overrides["keys"] = keys
    save_overrides(overrides)
    return overrides
