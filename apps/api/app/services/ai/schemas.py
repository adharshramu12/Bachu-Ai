"""Structured output schemas for agent reasoning.

Every model call is validated into one of these before it reaches the UI
(per the sprint directive). They extend ``CamelModel`` so:
- validation accepts the snake_case keys our prompts ask Gemma for
  (``populate_by_name``), and
- ``model_dump(by_alias=True)`` emits camelCase, keeping the whole wire contract
  consistent with packages/types.

Fields are permissive with safe defaults so a slightly-off model response still
validates rather than crashing a mission.
"""

from __future__ import annotations

from pydantic import Field

from app.schemas.base import CamelModel

# The five executing departments (CEO plans and decides separately).
DEPARTMENTS: tuple[str, ...] = ("cto", "finance", "marketing", "legal", "research")
ALL_ROLES: tuple[str, ...] = ("ceo", *DEPARTMENTS)

ROLE_LABELS: dict[str, str] = {
    "ceo": "CEO",
    "cto": "CTO",
    "finance": "Finance",
    "marketing": "Marketing",
    "legal": "Legal",
    "research": "Research",
}

# Per-role sampling temperature: precise/rigid seats run cold, generative seats
# run warm (see the boardroom spec — CTO ~0.3, CEO ~0.7, CFO ~0.2, etc.).
ROLE_TEMPERATURE: dict[str, float] = {
    "ceo": 0.7,  # visionary, generative
    "marketing": 0.7,  # bold, creative
    "research": 0.45,  # evidence-led but exploratory
    "cto": 0.3,  # precise, consistent
    "finance": 0.2,  # rigid, numeric
    "legal": 0.2,  # careful, conservative
}

Stance = str  # "supportive" | "cautious" | "opposed"


class Source(CamelModel):
    title: str
    url: str


class MissionPlan(CamelModel):
    summary: str
    objectives: list[str] = Field(default_factory=list)
    briefs: dict[str, str] = Field(default_factory=dict)  # department key -> brief


class DepartmentAnalysis(CamelModel):
    headline: str
    recommendation: str
    key_points: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    # Pre-mortem: assume it shipped and failed — the single most likely cause.
    failure_mode: str | None = None
    # The specific condition(s) under which a cautious/opposed seat flips to yes.
    conditions: list[str] = Field(default_factory=list)
    budget_impact: str | None = None
    stance: Stance = "supportive"
    confidence: float = 0.7


class DebateArgument(CamelModel):
    argument: str
    # The role key of the peer this turn is most directly addressing, if any.
    responding_to: str | None = None


class DebateResolution(CamelModel):
    resolution: str


class DebateConvergence(CamelModel):
    """CEO's round-2 checkpoint: has the boardroom converged, or does it need a closing round?"""

    converged: bool = False
    note: str = ""


class DebatePosition(CamelModel):
    round: int = 1
    speaker: str
    responding_to: str | None = None
    argument: str


class DebateRecord(CamelModel):
    topic: str
    participants: list[str] = Field(default_factory=list)
    positions: list[DebatePosition] = Field(default_factory=list)
    resolution: str


class FinalDecision(CamelModel):
    decision: str
    rationale: str
    approved_budget: str | None = None
    next_steps: list[str] = Field(default_factory=list)


class ExecutiveReport(CamelModel):
    summary: str  # markdown
    decision: FinalDecision
