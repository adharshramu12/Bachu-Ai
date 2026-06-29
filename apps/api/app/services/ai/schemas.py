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

Stance = str  # "supportive" | "cautious" | "opposed"


class MissionPlan(CamelModel):
    summary: str
    objectives: list[str] = Field(default_factory=list)
    briefs: dict[str, str] = Field(default_factory=dict)  # department key -> brief


class DepartmentAnalysis(CamelModel):
    headline: str
    recommendation: str
    key_points: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    budget_impact: str | None = None
    stance: Stance = "supportive"
    confidence: float = 0.7


class DebateArgument(CamelModel):
    argument: str


class DebateResolution(CamelModel):
    resolution: str


class DebatePosition(CamelModel):
    speaker: str
    argument: str


class DebateRecord(CamelModel):
    topic: str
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
