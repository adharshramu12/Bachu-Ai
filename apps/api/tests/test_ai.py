"""AI runtime tests (DB-independent).

Exercise the mock provider, structured-output validation, the prompts, and the
property the debate depends on (Finance opposes, Marketing supports)."""

from __future__ import annotations

from app.services.ai import prompts
from app.services.ai.provider import MockProvider, generate_validated
from app.services.ai.schemas import (
    DEPARTMENTS,
    DepartmentAnalysis,
    FinalDecision,
    MissionPlan,
)


async def test_mock_plan_validates_and_briefs_all_departments() -> None:
    provider = MockProvider()
    plan = await generate_validated(
        provider, MissionPlan, *prompts.planning_prompt("Launch", "Launch product X")
    )
    assert plan.summary
    assert set(DEPARTMENTS).issubset(plan.briefs.keys())


async def test_department_stances_trigger_a_debate() -> None:
    provider = MockProvider()
    stances: dict[str, str] = {}
    for dept in DEPARTMENTS:
        analysis = await generate_validated(
            provider,
            DepartmentAnalysis,
            *prompts.department_prompt(dept, "Launch", "Launch product X", "brief"),
        )
        stances[dept] = analysis.stance
    # The slice guarantees a real conflict for the demo debate.
    assert stances["finance"] == "opposed"
    assert stances["marketing"] == "supportive"


async def test_decision_validates() -> None:
    provider = MockProvider()
    decision = await generate_validated(
        provider,
        FinalDecision,
        *prompts.decision_prompt("Launch", "Launch product X", "analyses", "debate"),
    )
    assert decision.decision
    assert decision.next_steps


async def test_stream_text_emits_tokens() -> None:
    provider = MockProvider()
    chunks = [chunk async for chunk in provider.stream_text("system", "Goal: Launch product X")]
    assert "".join(chunks).strip()
