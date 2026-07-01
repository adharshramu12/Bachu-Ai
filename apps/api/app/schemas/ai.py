"""Schemas for the AI provider settings API."""

from __future__ import annotations

from app.schemas.base import CamelModel


class ProviderInfo(CamelModel):
    id: str
    label: str
    requires_key: bool
    default_model: str
    notes: str
    has_key: bool  # a key is configured (saved in-app or via env)


class AIConfig(CamelModel):
    provider: str  # the selected provider
    model: str  # the effective model for the selection
    active: str  # the provider actually running (after fallback to mock)
    active_label: str
    providers: list[ProviderInfo]


class AIConfigUpdate(CamelModel):
    # CamelModel maps the frontend's camelCase `apiKey` -> `api_key`.
    provider: str
    model: str | None = None
    api_key: str | None = None


class AITestRequest(CamelModel):
    """Optional body so 'Test connection' can check the form values
    (provider/model/key the user just picked) without saving first."""

    provider: str | None = None
    model: str | None = None
    api_key: str | None = None


class AITestResult(CamelModel):
    ok: bool
    provider: str
    detail: str
