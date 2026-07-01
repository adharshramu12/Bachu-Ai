"""Pluggable AI provider layer for the mission runtime.

One small abstraction, many backends — **local-first**:

- ``OpenAICompatibleProvider`` talks the OpenAI ``/chat/completions`` dialect,
  which covers **Ollama** (local, default), **OpenAI**, **NVIDIA NIM**,
  **OpenRouter**, and **Cerebras** — just a different base URL + key + model.
- ``AnthropicProvider`` talks Claude's native Messages API.
- ``MockProvider`` returns deterministic, believable output so the whole flow
  runs offline with zero setup (and so it is testable).

``get_provider()`` picks the backend from settings and **falls back to the mock**
when the selected provider isn't usable (no key, or Ollama not running), so a
fresh clone always works and upgrades to real AI the moment a model is present.

``generate_validated`` is the single entry point the orchestrator uses: it gets
JSON, validates it into a Pydantic model, and repairs once on failure.
"""

from __future__ import annotations

import asyncio
import json
import socket
from collections.abc import AsyncIterator
from typing import Any, Protocol, TypeVar
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, ValidationError

from app.core.config import Settings, get_settings
from app.core.logging import get_logger
from app.services.ai.runtime import load_overrides

logger = get_logger("ai")

T = TypeVar("T", bound=BaseModel)

# Sensible default model per backend (override with AI_MODEL).
DEFAULT_MODELS: dict[str, str] = {
    "ollama": "llama3.1",
    "openai": "gpt-4o-mini",
    "nvidia": "meta/llama-3.1-8b-instruct",
    "openrouter": "meta-llama/llama-3.1-8b-instruct",
    "anthropic": "claude-3-5-haiku-latest",
}


class AIProvider(Protocol):
    name: str

    async def complete_json(
        self, system: str, user: str, *, temperature: float | None = None
    ) -> dict[str, Any]: ...
    def stream_text(self, system: str, user: str) -> AsyncIterator[str]: ...


def _extract_json(text: str) -> str:
    """Best-effort extraction of a JSON object from a model reply."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lstrip().startswith("json"):
            cleaned = cleaned.lstrip()[4:]
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


# ---------------------------------------------------------------------------
# OpenAI-compatible (Ollama, OpenAI, NVIDIA NIM, OpenRouter, Cerebras)
# ---------------------------------------------------------------------------
class OpenAICompatibleProvider:
    def __init__(
        self,
        name: str,
        *,
        base_url: str,
        api_key: str | None,
        model: str,
        temperature: float,
        max_tokens: int,
        timeout: float,
        json_mode: bool = True,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.name = name
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._timeout = timeout
        self._json_mode = json_mode
        self._headers = {"Content-Type": "application/json", **(extra_headers or {})}
        if api_key:
            self._headers["Authorization"] = f"Bearer {api_key}"

    async def _chat(
        self, system: str, user: str, *, json_mode: bool, stream: bool, temperature: float | None
    ) -> Any:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self._temperature if temperature is None else temperature,
            "max_tokens": self._max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        if stream:
            payload["stream"] = True
        return payload

    async def complete_json(
        self, system: str, user: str, *, temperature: float | None = None
    ) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            content = await self._post_content(client, system, user, temperature)
        try:
            return dict(json.loads(_extract_json(content)))
        except (json.JSONDecodeError, ValueError):
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                repaired = await self._post_content(
                    client,
                    system,
                    user + "\n\nYour previous reply was not valid JSON. Return ONLY a JSON object.",
                    temperature,
                )
            return dict(json.loads(_extract_json(repaired)))

    async def _post_content(
        self, client: httpx.AsyncClient, system: str, user: str, temperature: float | None = None
    ) -> str:
        """POST once; if the server rejects JSON mode (400/422), retry without it."""
        payload = await self._chat(
            system, user, json_mode=self._json_mode, stream=False, temperature=temperature
        )
        try:
            resp = await client.post(
                f"{self._base_url}/chat/completions", json=payload, headers=self._headers
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if self._json_mode and exc.response.status_code in (400, 422):
                payload.pop("response_format", None)
                resp = await client.post(
                    f"{self._base_url}/chat/completions", json=payload, headers=self._headers
                )
                resp.raise_for_status()
            else:
                raise
        data: dict[str, Any] = resp.json()
        return str(data["choices"][0]["message"]["content"])

    async def stream_text(self, system: str, user: str) -> AsyncIterator[str]:
        payload = await self._chat(system, user, json_mode=False, stream=True, temperature=None)
        payload["max_tokens"] = min(self._max_tokens, 700)
        async with httpx.AsyncClient(timeout=self._timeout) as client:  # noqa: SIM117
            async with client.stream(
                "POST", f"{self._base_url}/chat/completions", json=payload, headers=self._headers
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    chunk = line[6:].strip()
                    if chunk == "[DONE]":
                        break
                    try:
                        delta = json.loads(chunk)["choices"][0]["delta"].get("content")
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
                    if delta:
                        yield str(delta)


# ---------------------------------------------------------------------------
# Anthropic (Claude) — native Messages API
# ---------------------------------------------------------------------------
class AnthropicProvider:
    name = "anthropic"

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        temperature: float,
        max_tokens: int,
        timeout: float,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._timeout = timeout
        self._headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

    def _payload(
        self, system: str, user: str, *, stream: bool, temperature: float | None = None
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "temperature": self._temperature if temperature is None else temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        if stream:
            body["stream"] = True
        return body

    async def complete_json(
        self, system: str, user: str, *, temperature: float | None = None
    ) -> dict[str, Any]:
        instructed = user + "\n\nReturn ONLY a single valid JSON object — no prose, no code fences."
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self._base_url}/messages",
                json=self._payload(system, instructed, stream=False, temperature=temperature),
                headers=self._headers,
            )
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()
        content = "".join(block.get("text", "") for block in data.get("content", []))
        return dict(json.loads(_extract_json(content)))

    async def stream_text(self, system: str, user: str) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:  # noqa: SIM117
            async with client.stream(
                "POST",
                f"{self._base_url}/messages",
                json=self._payload(system, user, stream=True),
                headers=self._headers,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    try:
                        event = json.loads(line[6:])
                    except json.JSONDecodeError:
                        continue
                    if event.get("type") == "content_block_delta":
                        text = event.get("delta", {}).get("text")
                        if text:
                            yield str(text)


# ---------------------------------------------------------------------------
# Mock (deterministic, offline-capable, zero-setup)
# ---------------------------------------------------------------------------
class MockProvider:
    name = "mock"

    @staticmethod
    def _field(user: str, label: str) -> str:
        for line in user.splitlines():
            if line.startswith(label):
                return line[len(label) :].strip()
        return ""

    def _goal(self, user: str) -> str:
        return self._field(user, "Goal:") or "the mission"

    async def complete_json(
        self, system: str, user: str, *, temperature: float | None = None
    ) -> dict[str, Any]:
        await asyncio.sleep(0.15)  # tiny delay so the cascade is visible
        goal = self._goal(user)
        if '"briefs"' in user:
            return self._plan(goal)
        if '"converged"' in user:
            return {
                "converged": True,
                "note": "Positions are clear; a closing round would just repeat them.",
            }
        if '"argument"' in user:
            return self._argument(system, user, goal)
        if '"resolution"' in user:
            return {
                "resolution": (
                    "We proceed in a phased way: approve a reduced first-phase budget to capture the "
                    "growth Marketing identified, while holding the larger spend until the metrics from "
                    "phase one clear Finance's threshold."
                )
            }
        if '"next_steps"' in user:
            return self._decision(goal)
        if '"stance"' in user:
            return self._department(system, goal)
        return {}

    async def stream_text(self, system: str, user: str) -> AsyncIterator[str]:
        goal = self._goal(user)
        text = (
            f"The organization approved a phased plan for {goal}. Every department reviewed the "
            "proposal in parallel, the full boardroom debated the tradeoffs, and the CEO approved a "
            "capped first-phase budget gated on phase-one metrics. Execution begins immediately with "
            "defined owners and checkpoints."
        )
        for word in text.split(" "):
            await asyncio.sleep(0.02)
            yield word + " "

    # -- believable canned content ------------------------------------------
    def _plan(self, goal: str) -> dict[str, Any]:
        return {
            "summary": (
                f"We will pursue {goal} with a cross-functional push, balancing ambition against cost "
                "and risk, and converging on a single executive decision."
            ),
            "objectives": [
                "Validate feasibility and demand",
                "Quantify cost and ROI",
                "Surface legal and compliance risk",
                "Agree a phased execution plan",
            ],
            "briefs": {
                "cto": "Assess technical feasibility, build effort, and engineering risk.",
                "finance": "Pressure-test the budget and ROI; flag if spend is unjustified.",
                "marketing": "Assess demand and the growth opportunity; propose go-to-market.",
                "legal": "Identify legal/compliance exposure and required mitigations.",
                "research": "Ground the decision in market data and the competitive landscape.",
            },
        }

    def _department(self, system: str, goal: str) -> dict[str, Any]:
        if "CFO" in system or "Finance" in system:
            return {
                "headline": "The budget as proposed is not justified yet.",
                "recommendation": "Cut initial spend by ~40% and gate the rest on phase-one metrics.",
                "key_points": ["Payback period is too long", "Fixed costs front-loaded"],
                "risks": ["Cash exposure if demand underdelivers"],
                "failure_mode": "We burn the full budget before phase-one proves demand, and run short on runway.",
                "conditions": [
                    "A capped phase-one budget",
                    "A clear metrics gate before the rest unlocks",
                ],
                "budget_impact": "-$400k vs proposal",
                "stance": "opposed",
                "confidence": 0.78,
            }
        if "Marketing" in system:
            return {
                "headline": "Strong window to expand — we should move boldly.",
                "recommendation": "Fund an aggressive launch to capture the open market segment now.",
                "key_points": ["Competitor gap is open", "High intent in target segment"],
                "risks": ["Window closes if we under-invest"],
                "failure_mode": "A timid launch cedes the open segment to a competitor who moves first.",
                "conditions": [],
                "budget_impact": "+$500k for launch",
                "stance": "supportive",
                "confidence": 0.81,
            }
        if "CTO" in system:
            return {
                "headline": "Feasible on our stack within a quarter.",
                "recommendation": "Build on existing infrastructure; no major rearchitecture needed.",
                "key_points": ["Reuses current services", "Low integration risk"],
                "risks": ["Scaling needs load testing"],
                "failure_mode": "Skipping load testing means it falls over at 10x traffic on launch day.",
                "conditions": ["A load test before public launch"],
                "budget_impact": "neutral",
                "stance": "supportive",
                "confidence": 0.74,
            }
        if "Counsel" in system or "Legal" in system:
            return {
                "headline": "Manageable risk with standard safeguards.",
                "recommendation": "Proceed with updated terms and a compliance review before launch.",
                "key_points": ["No blocking issues", "Standard data terms apply"],
                "risks": ["Regulatory ambiguity in one region"],
                "failure_mode": "Launching in the ambiguous region without review invites a regulator's notice.",
                "conditions": [
                    "A compliance review before launch",
                    "Updated data-processing terms",
                ],
                "budget_impact": "neutral",
                "stance": "cautious",
                "confidence": 0.7,
            }
        return {  # research
            "headline": "Market data supports the opportunity.",
            "recommendation": "Proceed, prioritizing the highest-intent segment first.",
            "key_points": ["TAM is growing", "Clear unmet need"],
            "risks": ["Data is two quarters old"],
            "failure_mode": "We act on stale data and misread a segment that has already shifted.",
            "conditions": ["Refresh the demand data before committing the full spend"],
            "budget_impact": "neutral",
            "stance": "supportive",
            "confidence": 0.72,
        }

    def _argument(self, system: str, user: str, goal: str) -> dict[str, Any]:
        if "Finance" in system or "CFO" in system:
            return {
                "argument": (
                    "Ambition is fine, but committing the full launch budget before we have "
                    "phase-one evidence is how we end up over-exposed. Approve a smaller first "
                    "tranche and we de-risk the whole bet without killing the upside."
                ),
                "responding_to": "marketing",
            }
        if "Marketing" in system:
            return {
                "argument": (
                    "If we under-fund the launch we hand the open segment to a competitor. The "
                    "window is now; a timid budget guarantees a mediocre result. Fund it properly "
                    "and we own the category."
                ),
                "responding_to": "finance",
            }
        if "CTO" in system:
            return {
                "argument": (
                    "Finance is right to gate spend, but the build risk is already contained — we "
                    "reuse existing infrastructure. I'll commit to a load test before public launch "
                    "so Finance's gate has a concrete signal to check."
                ),
                "responding_to": "finance",
            }
        if "Counsel" in system or "Legal" in system:
            return {
                "argument": (
                    "Marketing's timeline is workable, but I won't sign off without the compliance "
                    "review landing before launch, not after. That's the one condition I need in "
                    "writing."
                ),
                "responding_to": "marketing",
            }
        return {  # research
            "argument": (
                "The demand data backs Marketing's read, but it's two quarters old — I'd want it "
                "refreshed before we commit the full budget Finance is debating."
            ),
            "responding_to": "finance",
        }

    def _decision(self, goal: str) -> dict[str, Any]:
        return {
            "decision": f"Approve a phased plan for {goal}, starting with a capped first-phase budget.",
            "rationale": (
                "This captures the growth Marketing and Research identified while respecting Finance's "
                "cash discipline; the second tranche unlocks once phase-one metrics clear threshold."
            ),
            "approved_budget": "$300k phase one (of $800k total, gated)",
            "next_steps": [
                "Kick off phase-one build (CTO)",
                "Launch to the highest-intent segment (Marketing)",
                "Set phase-two budget gate and metrics (Finance)",
                "Complete compliance review before launch (Legal)",
            ],
        }


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------
_provider: AIProvider | None = None


def _ollama_running(base_url: str) -> bool:
    """Cheap synchronous TCP check so we can fall back to mock if Ollama is off."""
    parsed = urlparse(base_url)
    host = parsed.hostname or "localhost"
    port = parsed.port or 11434
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def _build_provider(
    s: Settings,
    *,
    provider: str | None = None,
    model: str | None = None,
    api_key: str | None = None,
) -> AIProvider:
    """Construct a provider, or raise ValueError if unusable.

    With no explicit args, uses the saved config (in-app Settings take
    precedence over env vars). Passing provider/model/api_key builds that
    config without saving it — used to test the form before committing.
    """
    overrides = load_overrides()
    keys: dict[str, str] = overrides.get("keys", {})
    provider = provider or overrides.get("provider") or s.ai_provider
    model = (
        model
        or overrides.get("model")
        or s.ai_model
        or DEFAULT_MODELS.get(provider, s.cerebras_model)
    )
    common: dict[str, Any] = {
        "temperature": s.ai_temperature,
        "max_tokens": s.ai_max_tokens,
        "timeout": s.ai_timeout_seconds,
    }

    def key_for(name: str, env_value: str | None) -> str | None:
        return api_key or keys.get(name) or env_value

    if provider == "mock":
        return MockProvider()

    if provider == "ollama":
        if not _ollama_running(s.ollama_base_url):
            raise ValueError("Ollama is not running on " + s.ollama_base_url)
        return OpenAICompatibleProvider(
            "ollama", base_url=s.ollama_base_url, api_key=None, model=model, **common
        )

    if provider == "openai":
        api_key = key_for("openai", s.openai_api_key)
        if not api_key:
            raise ValueError("No OpenAI API key configured")
        return OpenAICompatibleProvider(
            "openai", base_url=s.openai_base_url, api_key=api_key, model=model, **common
        )

    if provider == "nvidia":
        api_key = key_for("nvidia", s.nvidia_api_key)
        if not api_key:
            raise ValueError("No NVIDIA NIM API key configured")
        return OpenAICompatibleProvider(
            "nvidia", base_url=s.nvidia_base_url, api_key=api_key, model=model, **common
        )

    if provider == "openrouter":
        api_key = key_for("openrouter", s.openrouter_api_key)
        if not api_key:
            raise ValueError("No OpenRouter API key configured")
        return OpenAICompatibleProvider(
            "openrouter",
            base_url=s.openrouter_base_url,
            api_key=api_key,
            model=model,
            extra_headers={"HTTP-Referer": s.web_app_url, "X-Title": "BACHU"},
            **common,
        )

    if provider == "cerebras":
        api_key = key_for("cerebras", s.cerebras_api_key)
        if not api_key:
            raise ValueError("No Cerebras API key configured")
        return OpenAICompatibleProvider(
            "cerebras",
            base_url=s.cerebras_base_url,
            api_key=api_key,
            model=model,
            **common,
        )

    if provider == "anthropic":
        api_key = key_for("anthropic", s.anthropic_api_key)
        if not api_key:
            raise ValueError("No Anthropic API key configured")
        return AnthropicProvider(
            base_url=s.anthropic_base_url, api_key=api_key, model=model, **common
        )

    raise ValueError(f"Unknown AI provider: {provider}")


def get_provider() -> AIProvider:
    global _provider
    if _provider is None:
        settings = get_settings()
        try:
            _provider = _build_provider(settings)
            logger.info("ai_provider", provider=_provider.name)
        except ValueError as exc:
            logger.warning("ai_provider_fallback", provider="mock", reason=str(exc))
            _provider = MockProvider()
    return _provider


def reset_provider() -> None:
    """Drop the cached provider (used by tests / after settings change)."""
    global _provider
    _provider = None


async def generate_validated(
    provider: AIProvider,
    model_cls: type[T],
    system: str,
    user: str,
    *,
    temperature: float | None = None,
) -> T:
    """Get JSON, validate into ``model_cls``, repair once on failure."""
    raw = await provider.complete_json(system, user, temperature=temperature)
    try:
        return model_cls.model_validate(raw)
    except ValidationError as exc:
        logger.warning("ai_validation_retry", model=model_cls.__name__, error=str(exc)[:200])
        repaired = await provider.complete_json(
            system,
            user
            + f"\n\nYour JSON failed validation ({exc}). Return valid JSON with the required keys.",
            temperature=temperature,
        )
        return model_cls.model_validate(repaired)
