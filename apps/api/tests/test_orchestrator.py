"""End-to-end orchestration test (no DB / no network).

Drives ``MissionOrchestrator._run_mission`` with the mock provider and fakes for
the session and event emission, then resolves the human checkpoint. Verifies the
full lifecycle: plan → parallel departments → debate → decision → report →
approval → completion + memory.
"""

from __future__ import annotations

import asyncio
import uuid
from types import SimpleNamespace
from typing import Any

from app.services import checkpoints
from app.services.ai.provider import MockProvider
from app.services.bus import InMemoryBus
from app.services.orchestrator import MissionOrchestrator


class FakeSession:
    def add(self, _obj: Any) -> None:  # sync, like SQLAlchemy
        pass

    async def commit(self) -> None:
        pass

    async def flush(self) -> None:
        pass

    async def refresh(self, _obj: Any) -> None:
        pass


async def test_full_mission_lifecycle(monkeypatch: Any) -> None:
    # Keep the test hermetic: no live web research (no network, deterministic).
    async def _no_research(_query: str) -> None:
        return None

    async def _no_role_research(_role: str, _query: str) -> None:
        return None

    monkeypatch.setattr("app.services.research.research", _no_research)
    monkeypatch.setattr("app.services.knowledge.router.gather_for_role", _no_role_research)

    mission_id = uuid.uuid4()
    orch = MissionOrchestrator(mission_id)
    orch.session = FakeSession()  # type: ignore[assignment]
    orch.provider = MockProvider()
    orch.bus = InMemoryBus()
    orch._mission = SimpleNamespace(  # type: ignore[assignment]
        id=mission_id,
        organization_id=uuid.uuid4(),
        title="Launch",
        goal="Launch our API product",
        plan=None,
        final_decision=None,
        executive_summary=None,
        status="queued",
        approval_status=None,
        approval_note=None,
        error=None,
    )

    events: list[tuple[str, dict[str, Any]]] = []

    async def record(type_: str, payload: dict[str, Any], *, persist: bool = True) -> None:
        events.append((type_, payload))

    orch.emit = record  # type: ignore[assignment]

    task = asyncio.create_task(orch._run_mission())

    # Wait for the approval checkpoint, then approve.
    for _ in range(300):
        if checkpoints.is_awaiting(str(mission_id)):
            break
        await asyncio.sleep(0.02)
    assert checkpoints.is_awaiting(str(mission_id)), "mission never reached approval"
    checkpoints.resolve(str(mission_id), {"action": "approve"})

    await asyncio.wait_for(task, timeout=15)

    types_ = [t for t, _ in events]
    # Every department reported.
    completed_roles = {p["role"] for t, p in events if t == "agent.completed" and "role" in p}
    assert {"ceo", "cto", "finance", "marketing", "legal", "research"} <= completed_roles

    # The full boardroom debated: all 5 departments, every time.
    opened = next(p for t, p in events if t == "debate.opened")
    assert set(opened["participants"]) == {"cto", "finance", "marketing", "legal", "research"}
    assert "debate.resolved" in types_

    # Two rounds always run (opening + rebuttal); the mock always converges,
    # so the closing round is skipped — 5 participants x 2 rounds.
    turn_events = [p for t, p in events if t == "debate.turn"]
    assert len(turn_events) == 10
    turn_speakers = {p["speaker"] for p in turn_events}
    assert turn_speakers == {"cto", "finance", "marketing", "legal", "research"}
    assert {p["round"] for p in turn_events} == {1, 2}
    round_completions = [p["round"] for t, p in events if t == "debate.round.completed"]
    assert round_completions == [1, 2]
    # A decision was made, report produced, checkpoint resolved, memory saved, done.
    assert "decision.made" in types_
    assert "report.ready" in types_
    assert "checkpoint.resolved" in types_
    assert "memory.saved" in types_
    assert "mission.completed" in types_

    # Result persisted to the (fake) mission row.
    assert orch.mission.final_decision is not None
    assert orch.mission.executive_summary
    assert orch.mission.approval_status == "approved"
    assert orch.mission.status == "completed"
