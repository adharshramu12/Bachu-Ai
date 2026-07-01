"""AI provider settings endpoints.

Lets the UI see the active model backend and switch between providers
(Ollama, NVIDIA NIM, OpenRouter, OpenAI, Anthropic, Cerebras) at runtime,
persisting the choice + key locally via :mod:`app.services.ai.runtime`.
"""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.schemas.ai import AIConfig, AIConfigUpdate, AITestRequest, AITestResult, ProviderInfo
from app.schemas.base import Ok, ok
from app.services.ai import runtime
from app.services.ai.provider import MockProvider, _build_provider, get_provider, reset_provider

router = APIRouter(prefix="/ai", tags=["ai"])


def _has_key(provider_id: str, saved_keys: dict[str, str]) -> bool:
    meta = runtime.provider_meta(provider_id)
    if meta is None or not meta.requires_key:
        return True
    if saved_keys.get(provider_id):
        return True
    # Fall back to env-configured keys.
    s = get_settings()
    env_key = getattr(s, f"{provider_id}_api_key", None)
    return bool(env_key)


def _current_config() -> AIConfig:
    s = get_settings()
    overrides = runtime.load_overrides()
    saved_keys: dict[str, str] = overrides.get("keys", {})
    selected = overrides.get("provider") or s.ai_provider
    selected_meta = runtime.provider_meta(selected)
    model = (
        overrides.get("model")
        or s.ai_model
        or (selected_meta.default_model if selected_meta else s.cerebras_model)
    )
    # The provider that will actually run (mock if the selection is unusable).
    active = get_provider().name
    active_meta = runtime.provider_meta(active)

    providers = [
        ProviderInfo(
            id=p.id,
            label=p.label,
            requires_key=p.requires_key,
            default_model=p.default_model,
            notes=p.notes,
            has_key=_has_key(p.id, saved_keys),
        )
        for p in runtime.PROVIDER_CATALOG
    ]
    return AIConfig(
        provider=selected,
        model=model,
        active=active,
        active_label=active_meta.label if active_meta else active,
        providers=providers,
    )


@router.get("/config", response_model=Ok[AIConfig])
async def get_config() -> Ok[AIConfig]:
    return ok(_current_config())


@router.put("/config", response_model=Ok[AIConfig])
async def update_config(body: AIConfigUpdate) -> Ok[AIConfig]:
    if runtime.provider_meta(body.provider) is None:
        raise HTTPException(status_code=422, detail=f"Unknown provider: {body.provider}")
    runtime.update_config(provider=body.provider, model=body.model, api_key=body.api_key)
    reset_provider()  # next mission picks up the new provider
    return ok(_current_config())


@router.post("/config/test", response_model=Ok[AITestResult])
async def test_config(body: AITestRequest | None = None) -> Ok[AITestResult]:
    """Try a provider with a tiny request.

    If a body is given, test those form values (without saving); otherwise test
    the saved config. This lets the UI validate a selection before committing.
    """
    s = get_settings()
    requested = (body.provider if body else None) or "mock"
    try:
        if body and body.provider:
            provider = _build_provider(
                s, provider=body.provider, model=body.model, api_key=body.api_key
            )
        else:
            provider = _build_provider(s)
    except ValueError as exc:
        return ok(AITestResult(ok=False, provider=requested, detail=str(exc)))

    if isinstance(provider, MockProvider):
        return ok(AITestResult(ok=True, provider="mock", detail="Demo mode — no live model."))

    try:
        await asyncio.wait_for(
            provider.complete_json("You are a connectivity test.", 'Reply with {"ok": true}.'),
            timeout=25,
        )
    except Exception as exc:  # noqa: BLE001 - report any failure to the UI
        return ok(AITestResult(ok=False, provider=provider.name, detail=str(exc)[:240]))
    return ok(AITestResult(ok=True, provider=provider.name, detail="Connected successfully."))
