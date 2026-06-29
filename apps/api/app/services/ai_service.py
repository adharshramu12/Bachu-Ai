"""AI service abstraction — SKELETON ONLY.

This is the seam the AI orchestration phase (Prompt 3) builds against. It
defines the *interface* the rest of the system will depend on, so wiring in
Cerebras/Gemma later does not ripple through the codebase. It makes NO network
calls and holds NO orchestration logic in the foundation phase.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.core.config import get_settings


@dataclass(frozen=True)
class ModelInfo:
    provider: str
    model: str
    configured: bool


class AIProvider(Protocol):
    """Contract Prompt 3 implements (e.g. a CerebrasGemmaProvider)."""

    async def complete(self, prompt: str) -> str: ...


class AIService:
    """Foundation placeholder. Exposes only what's safe now: which model is
    configured. Generation is intentionally not implemented."""

    def __init__(self) -> None:
        self._settings = get_settings()

    def model_info(self) -> ModelInfo:
        return ModelInfo(
            provider="cerebras",
            model=self._settings.cerebras_model,
            configured=bool(self._settings.cerebras_api_key),
        )

    async def complete(self, prompt: str) -> str:  # noqa: ARG002 - placeholder
        raise NotImplementedError(
            "AIService.complete is implemented in the AI orchestration phase (Prompt 3)."
        )
