"""AI provider abstraction for the mission runtime.

- ``CerebrasProvider`` calls Gemma on Cerebras (OpenAI-compatible API), forces
  JSON, and repairs a malformed reply once.
- ``MockProvider`` returns deterministic, believable structured output so the
  whole flow runs and demos offline (no API key) — and so it is testable.

``generate_validated`` is the single entry point the orchestrator uses: it gets
JSON, validates it into a Pydantic model, and repairs once on failure.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any, Protocol, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("ai")

T = TypeVar("T", bound=BaseModel)


class AIProvider(Protocol):
    name: str

    async def complete_json(self, system: str, user: str) -> dict[str, Any]: ...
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
# Cerebras (Gemma)
# ---------------------------------------------------------------------------
class CerebrasProvider:
    name = "cerebras"

    def __init__(self) -> None:
        s = get_settings()
        self._model = s.cerebras_model
        self._base_url = s.cerebras_base_url.rstrip("/")
        self._headers = {"Authorization": f"Bearer {s.cerebras_api_key}"}
        self._timeout = s.cerebras_timeout_seconds

    async def _chat(self, system: str, user: str, *, json_mode: bool) -> str:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.6,
            "max_tokens": 1200,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self._base_url}/chat/completions", json=payload, headers=self._headers
            )
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()
        return str(data["choices"][0]["message"]["content"])

    async def complete_json(self, system: str, user: str) -> dict[str, Any]:
        content = await self._chat(system, user, json_mode=True)
        try:
            return dict(json.loads(_extract_json(content)))
        except (json.JSONDecodeError, ValueError):
            repaired = await self._chat(
                system,
                user
                + "\n\nYour previous reply was not valid JSON. Return ONLY a valid JSON object.",
                json_mode=True,
            )
            return dict(json.loads(_extract_json(repaired)))

    async def stream_text(self, system: str, user: str) -> AsyncIterator[str]:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.7,
            "max_tokens": 600,
            "stream": True,
        }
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
# Mock (deterministic, offline-capable, demo-safe)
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

    async def complete_json(self, system: str, user: str) -> dict[str, Any]:
        await asyncio.sleep(0.15)  # tiny delay so the cascade is visible
        goal = self._goal(user)
        if '"briefs"' in user:
            return self._plan(goal)
        if '"argument"' in user:
            return {"argument": self._argument(system, user, goal)}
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
            f"The organization aligned on a clear path for {goal}. After parallel review by every "
            "department and a focused debate between Finance and Marketing, the CEO approved a phased "
            "plan that captures the upside while keeping spend disciplined. Execution begins immediately "
            "with defined owners and checkpoints."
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
                "budget_impact": "neutral",
                "stance": "cautious",
                "confidence": 0.7,
            }
        return {  # research
            "headline": "Market data supports the opportunity.",
            "recommendation": "Proceed, prioritizing the highest-intent segment first.",
            "key_points": ["TAM is growing", "Clear unmet need"],
            "risks": ["Data is two quarters old"],
            "budget_impact": "neutral",
            "stance": "supportive",
            "confidence": 0.72,
        }

    def _argument(self, system: str, user: str, goal: str) -> str:
        if "Finance" in system or "CFO" in system:
            return (
                "Ambition is fine, but committing the full launch budget before we have phase-one "
                "evidence is how we end up over-exposed. Approve a smaller first tranche and we de-risk "
                "the whole bet without killing the upside."
            )
        return (
            "If we under-fund the launch we hand the open segment to a competitor. The window is now; a "
            "timid budget guarantees a mediocre result. Fund it properly and we own the category."
        )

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


_provider: AIProvider | None = None


def get_provider() -> AIProvider:
    global _provider
    if _provider is None:
        settings = get_settings()
        if settings.ai_live:
            logger.info("ai_provider", provider="cerebras", model=settings.cerebras_model)
            _provider = CerebrasProvider()
        else:
            logger.info("ai_provider", provider="mock", reason="no CEREBRAS_API_KEY")
            _provider = MockProvider()
    return _provider


async def generate_validated(provider: AIProvider, model_cls: type[T], system: str, user: str) -> T:
    """Get JSON, validate into ``model_cls``, repair once on failure."""
    raw = await provider.complete_json(system, user)
    try:
        return model_cls.model_validate(raw)
    except ValidationError as exc:
        logger.warning("ai_validation_retry", model=model_cls.__name__, error=str(exc)[:200])
        repaired = await provider.complete_json(
            system,
            user
            + f"\n\nYour JSON failed validation ({exc}). Return valid JSON with the required keys.",
        )
        return model_cls.model_validate(repaired)
