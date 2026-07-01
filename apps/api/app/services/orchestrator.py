"""Mission orchestrator — the Sprint 1 engine.

Runs as an in-process async task. Drives the full lifecycle, streaming every
step as events (Postgres + bus → WebSocket):

  plan (CEO) → 5 departments in parallel → full boardroom debate (up to 3
  rounds) → CEO decision → streamed executive report → human approval → memory
  saved.

All reasoning goes through the AI provider (Gemma on Cerebras, or the mock when
no key is set). Every model output is validated before it is emitted.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.session import get_sessionmaker
from app.models.event import Event
from app.models.memory import Memory
from app.models.mission import Mission
from app.services import checkpoints
from app.services import mission_status as ms
from app.services.ai import prompts
from app.services.ai.provider import generate_validated, get_provider
from app.services.ai.schemas import (
    ALL_ROLES,
    DEPARTMENTS,
    ROLE_LABELS,
    ROLE_TEMPERATURE,
    DebateArgument,
    DebateConvergence,
    DebatePosition,
    DebateRecord,
    DebateResolution,
    DepartmentAnalysis,
    FinalDecision,
    MissionPlan,
)
from app.services.bus import channel_for, get_event_bus

logger = get_logger("orchestrator")

_APPROVAL_TIMEOUT_SECONDS = 600.0
_MAX_APPROVAL_ROUNDS = 2

# Keep references so background tasks aren't garbage-collected.
_tasks: set[asyncio.Task[None]] = set()


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _format_transcript(positions: list[DebatePosition]) -> str:
    """Render the boardroom transcript so far as plain text for the next prompt."""
    lines = []
    for p in positions:
        addressed = (
            f" (to {ROLE_LABELS.get(p.responding_to, p.responding_to)})" if p.responding_to else ""
        )
        lines.append(f"[Round {p.round}] {ROLE_LABELS[p.speaker]}{addressed}: {p.argument}")
    return "\n".join(lines)


def launch(mission_id: uuid.UUID) -> None:
    """Start a mission run in the background."""
    task = asyncio.create_task(MissionOrchestrator(mission_id).run())
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


class MissionOrchestrator:
    session: AsyncSession  # set at the start of run()

    def __init__(self, mission_id: uuid.UUID) -> None:
        self.mission_id = mission_id
        self.bus = get_event_bus()
        self.provider = get_provider()
        self.channel = channel_for(str(mission_id))
        self._seq = 0
        self._mission: Mission | None = None
        # Departments run in parallel (asyncio.gather) but share one DB session,
        # which forbids concurrent operations. This serializes the seq counter
        # and every persist so the parallel phase stays safe.
        self._lock = asyncio.Lock()
        # Live web research brief injected into every seat's reasoning (or None).
        self._research_brief: str | None = None

    @property
    def mission(self) -> Mission:
        assert self._mission is not None
        return self._mission

    # -- event emission -----------------------------------------------------
    async def emit(self, type_: str, payload: dict[str, Any], *, persist: bool = True) -> None:
        async with self._lock:
            self._seq += 1
            envelope: dict[str, Any] = {
                "type": type_,
                "missionId": str(self.mission_id),
                "seq": self._seq,
                "ts": _now_iso(),
                "payload": payload,
            }
            if persist and self._mission is not None:
                self.session.add(
                    Event(
                        organization_id=self.mission.organization_id,
                        mission_id=self.mission.id,
                        type=type_,
                        payload=envelope,
                    )
                )
                await self.session.commit()
        await self.bus.publish(self.channel, envelope)

    async def _set_status(self, status: str) -> None:
        self.mission.status = status
        await self.session.commit()
        await self.emit("mission.status", {"status": status})

    async def _gather_research(self, query: str) -> None:
        """Best-effort live web research; grounds every seat. Never fails a mission."""
        await self.emit("research.started", {"query": query}, persist=False)
        try:
            from app.services.research import research

            brief = await research(query)
        except Exception as exc:  # noqa: BLE001 - research must never break a run
            logger.warning("research_error", error=str(exc)[:200])
            brief = None
        if brief is None:
            await self.emit("research.completed", {"sources": [], "enabled": False})
            return
        self._research_brief = brief.brief
        sources = [
            {"title": s.title, "url": s.url, "tier": s.tier, "kind": s.kind} for s in brief.sources
        ]
        await self.emit("research.completed", {"sources": sources, "count": len(sources)})

    # -- main run -----------------------------------------------------------
    async def run(self) -> None:
        sessionmaker = get_sessionmaker()
        async with sessionmaker() as session:
            self.session = session
            mission = (
                await session.execute(select(Mission).where(Mission.id == self.mission_id))
            ).scalar_one_or_none()
            if mission is None:
                logger.warning("mission_not_found", mission_id=str(self.mission_id))
                return
            self._mission = mission
            try:
                await self._run_mission()
            except Exception as exc:  # noqa: BLE001 - any failure → mark failed, never crash silently
                logger.error("mission_failed", mission_id=str(self.mission_id), error=str(exc))
                mission.status = ms.FAILED
                mission.error = str(exc)[:1000]
                await session.commit()
                await self.emit("mission.failed", {"error": str(exc)[:300]})
            finally:
                checkpoints.clear(str(self.mission_id))

    async def _run_mission(self) -> None:
        mission = self.mission
        title = mission.title
        goal = mission.goal or mission.title

        await self.emit(
            "mission.started",
            {
                "title": title,
                "goal": goal,
                "roles": list(ALL_ROLES),
                "provider": self.provider.name,
            },
        )
        await self._set_status(ms.PLANNING)
        for role in ALL_ROLES:
            await self.emit("agent.waiting", {"role": role}, persist=False)

        # 0) Live web research — grounds every seat in current, cited facts.
        await self._gather_research(goal or title)

        # 1) CEO plans
        await self.emit("agent.thinking", {"role": "ceo", "phase": "planning"}, persist=False)
        plan = await generate_validated(
            self.provider,
            MissionPlan,
            *prompts.planning_prompt(title, goal, self._research_brief),
            temperature=ROLE_TEMPERATURE.get("ceo"),
        )
        mission.plan = plan.model_dump(by_alias=True)
        await self.session.commit()
        await self.emit(
            "agent.completed",
            {"role": "ceo", "phase": "planning", "output": plan.model_dump(by_alias=True)},
        )

        # 2) Departments execute in parallel
        await self._set_status(ms.EXECUTING)
        analyses = await self._run_departments(title, goal, plan)

        # 3) Full boardroom debate — every department, up to 3 rounds
        debate = await self._run_boardroom(title, goal, analyses)

        # 4) CEO decision
        decision = await self._decide(title, goal, analyses, debate)
        mission.final_decision = decision.model_dump(by_alias=True)
        await self.session.commit()

        # 5) Streamed executive report
        await self._stream_report(title, goal, decision, debate)

        # 6) Human approval (with one optional revision round)
        decision, approval = await self._await_approval(title, goal, analyses, debate, decision)

        # 7) Finalize + memory
        await self._finalize(title, decision, approval)

    async def _run_departments(
        self, title: str, goal: str, plan: MissionPlan
    ) -> dict[str, DepartmentAnalysis]:
        async def run_one(dept: str) -> tuple[str, DepartmentAnalysis]:
            await self.emit("agent.thinking", {"role": dept}, persist=False)
            brief = plan.briefs.get(
                dept, f"Analyze this mission from a {ROLE_LABELS[dept]} perspective."
            )

            role_brief: str | None = None
            try:
                from app.services.knowledge.router import gather_for_role

                role_research = await gather_for_role(dept, brief)
            except Exception as exc:  # noqa: BLE001 - role research must never break a run
                logger.warning("role_research_error", dept=dept, error=str(exc)[:200])
                role_research = None
            if role_research is not None:
                role_brief = role_research.brief
                role_sources = [
                    {"title": s.title, "url": s.url, "tier": s.tier, "kind": s.kind}
                    for s in role_research.sources
                ]
                await self.emit(
                    "research.role.completed",
                    {"role": dept, "sources": role_sources, "count": len(role_sources)},
                    persist=False,
                )

            try:
                analysis = await generate_validated(
                    self.provider,
                    DepartmentAnalysis,
                    *prompts.department_prompt(
                        dept, title, goal, brief, self._research_brief, role_brief
                    ),
                    temperature=ROLE_TEMPERATURE.get(dept),
                )
            except Exception as exc:  # noqa: BLE001 - one bad dept must not kill the mission
                logger.warning("department_fallback", dept=dept, error=str(exc)[:200])
                analysis = DepartmentAnalysis(
                    headline="Analysis unavailable",
                    recommendation="Proceed with caution; revisit this area.",
                    stance="cautious",
                )
            await self.emit(
                "agent.completed", {"role": dept, "output": analysis.model_dump(by_alias=True)}
            )
            return dept, analysis

        results = await asyncio.gather(*(run_one(d) for d in DEPARTMENTS))
        return dict(results)

    async def _run_boardroom(
        self, title: str, goal: str, analyses: dict[str, DepartmentAnalysis]
    ) -> DebateRecord:
        """Full boardroom debate: all 5 departments, up to 3 rounds.

        Round 1 (openings) and round 2 (rebuttals) always run; round 3
        (closing) only runs if the CEO's round-2 convergence check says the
        team hasn't settled yet. Every round runs in parallel across all
        participants, same concurrency pattern as ``_run_departments``.
        """
        participants = list(DEPARTMENTS)
        await self._set_status(ms.DEBATING)

        stance_counts = {"opposed": 0, "cautious": 0, "supportive": 0}
        for d in participants:
            stance_counts[analyses[d].stance] = stance_counts.get(analyses[d].stance, 0) + 1
        topic = (
            f"Full boardroom review — {stance_counts['opposed']} opposed, "
            f"{stance_counts['cautious']} cautious, {stance_counts['supportive']} supportive."
        )
        await self.emit(
            "debate.opened",
            {
                "topic": topic,
                "participants": participants,
                "labels": [ROLE_LABELS[d] for d in participants],
            },
        )

        transcript: list[DebatePosition] = []

        async def speak(dept: str, round_no: int, prompt: tuple[str, str]) -> DebatePosition:
            await self.emit("agent.thinking", {"role": dept, "phase": "debate"}, persist=False)
            arg = await generate_validated(
                self.provider, DebateArgument, *prompt, temperature=ROLE_TEMPERATURE.get(dept)
            )
            pos = DebatePosition(
                round=round_no, speaker=dept, responding_to=arg.responding_to, argument=arg.argument
            )
            await self.emit(
                "debate.turn",
                {
                    "round": round_no,
                    "speaker": dept,
                    "label": ROLE_LABELS[dept],
                    "respondingTo": arg.responding_to,
                    "argument": arg.argument,
                },
            )
            # Restore the department card to its completed analysis — while
            # speaking it's flipped to "thinking", otherwise it'd stay stuck.
            await self.emit(
                "agent.completed",
                {"role": dept, "output": analyses[dept].model_dump(by_alias=True)},
                persist=False,
            )
            return pos

        # Round 1 — openings, each dept aware of every peer's stance/headline.
        peers_summary = "\n".join(
            f"{ROLE_LABELS[d]} ({analyses[d].stance}): "
            f"{analyses[d].headline} — {analyses[d].recommendation}"
            for d in participants
        )
        round1 = await asyncio.gather(
            *(
                speak(
                    d,
                    1,
                    prompts.debate_opening_prompt(
                        d, title, goal, analyses[d].recommendation, peers_summary
                    ),
                )
                for d in participants
            )
        )
        transcript.extend(round1)
        await self.emit("debate.round.completed", {"round": 1}, persist=False)

        # Round 2 — rebuttals, given the full transcript so far.
        transcript_so_far = _format_transcript(transcript)
        round2 = await asyncio.gather(
            *(
                speak(d, 2, prompts.debate_rebuttal_prompt(d, title, goal, transcript_so_far))
                for d in participants
            )
        )
        transcript.extend(round2)
        await self.emit("debate.round.completed", {"round": 2}, persist=False)

        # CEO checkpoint — converged, or does the boardroom need a closing round?
        await self.emit("agent.thinking", {"role": "ceo", "phase": "mediating"}, persist=False)
        convergence = await generate_validated(
            self.provider,
            DebateConvergence,
            *prompts.debate_convergence_prompt(title, goal, _format_transcript(transcript)),
            temperature=ROLE_TEMPERATURE.get("ceo"),
        )

        if not convergence.converged:
            round3 = await asyncio.gather(
                *(
                    speak(
                        d,
                        3,
                        prompts.debate_rebuttal_prompt(
                            d, title, goal, _format_transcript(transcript), closing=True
                        ),
                    )
                    for d in participants
                )
            )
            transcript.extend(round3)
            await self.emit("debate.round.completed", {"round": 3}, persist=False)

        await self.emit("agent.thinking", {"role": "ceo", "phase": "mediating"}, persist=False)
        res = await generate_validated(
            self.provider,
            DebateResolution,
            *prompts.debate_resolution_prompt(title, goal, topic, _format_transcript(transcript)),
            temperature=ROLE_TEMPERATURE.get("ceo"),
        )
        await self.emit("debate.resolved", {"resolution": res.resolution})
        return DebateRecord(
            topic=topic, participants=participants, positions=transcript, resolution=res.resolution
        )

    async def _decide(
        self,
        title: str,
        goal: str,
        analyses: dict[str, DepartmentAnalysis],
        debate: DebateRecord | None,
        extra_note: str | None = None,
    ) -> FinalDecision:
        await self.emit("agent.thinking", {"role": "ceo", "phase": "deciding"}, persist=False)
        analyses_text = "\n".join(
            f"{ROLE_LABELS[d]} ({analyses[d].stance}, conf {analyses[d].confidence:.2f}): "
            f"{analyses[d].recommendation} [budget: {analyses[d].budget_impact or 'n/a'}]"
            for d in DEPARTMENTS
        )
        debate_text = None
        if debate is not None:
            debate_text = f"Topic: {debate.topic}\nResolution: {debate.resolution}"
        if extra_note:
            debate_text = (debate_text or "") + f"\nHuman revision request: {extra_note}"
        decision = await generate_validated(
            self.provider,
            FinalDecision,
            *prompts.decision_prompt(title, goal, analyses_text, debate_text),
            temperature=ROLE_TEMPERATURE.get("ceo"),
        )
        await self.emit(
            "decision.made",
            {"decision": decision.model_dump(by_alias=True), "revised": extra_note is not None},
        )
        await self.emit(
            "agent.completed",
            {"role": "ceo", "phase": "deciding", "output": decision.model_dump(by_alias=True)},
        )
        return decision

    async def _stream_report(
        self, title: str, goal: str, decision: FinalDecision, debate: DebateRecord | None
    ) -> None:
        await self.emit("report.streaming", {}, persist=False)
        system, user = prompts.report_prompt(
            title,
            goal,
            decision.decision,
            decision.rationale,
            decision.approved_budget,
            decision.next_steps,
            debate.resolution if debate else None,
        )
        buffer = ""
        full = ""
        async for chunk in self.provider.stream_text(system, user):
            buffer += chunk
            full += chunk
            if len(buffer) >= 24:
                await self.emit("report.delta", {"text": buffer}, persist=False)
                buffer = ""
        if buffer:
            await self.emit("report.delta", {"text": buffer}, persist=False)
        self.mission.executive_summary = full.strip()
        await self.session.commit()
        await self.emit("report.ready", {"summary": self.mission.executive_summary})

    async def _await_approval(
        self,
        title: str,
        goal: str,
        analyses: dict[str, DepartmentAnalysis],
        debate: DebateRecord | None,
        decision: FinalDecision,
    ) -> tuple[FinalDecision, dict[str, Any]]:
        rounds = 0
        while True:
            rounds += 1
            await self._set_status(ms.AWAITING_APPROVAL)
            event = checkpoints.register(str(self.mission_id))
            await self.emit(
                "checkpoint.requested",
                {
                    "summary": self.mission.executive_summary,
                    "decision": decision.model_dump(by_alias=True),
                    "round": rounds,
                },
            )
            try:
                await asyncio.wait_for(event.wait(), timeout=_APPROVAL_TIMEOUT_SECONDS)
                result = checkpoints.take_decision(str(self.mission_id)) or {"action": "approve"}
            except TimeoutError:
                result = {"action": "approve", "note": "auto-approved (timeout)"}

            action = str(result.get("action", "approve"))
            note = result.get("note")
            await self.emit(
                "checkpoint.resolved", {"action": action, "note": note, "round": rounds}
            )

            if action == "reject":
                return decision, {"status": ms.REJECTED, "note": note}
            if action == "revise" and rounds < _MAX_APPROVAL_ROUNDS:
                await self._set_status(ms.REVISING)
                decision = await self._decide(
                    title, goal, analyses, debate, extra_note=str(note or "")
                )
                self.mission.final_decision = decision.model_dump(by_alias=True)
                await self.session.commit()
                await self._stream_report(title, goal, decision, debate)
                continue
            return decision, {"status": "approved", "note": note}

    async def _finalize(
        self, title: str, decision: FinalDecision, approval: dict[str, Any]
    ) -> None:
        mission = self.mission
        note = approval.get("note")
        if approval["status"] == ms.REJECTED:
            mission.approval_status = "rejected"
            mission.approval_note = note
            await self._set_status(ms.REJECTED)
            await self.emit("mission.completed", {"status": ms.REJECTED})
            return

        mission.approval_status = "approved"
        mission.approval_note = note
        memory = Memory(
            organization_id=mission.organization_id,
            mission_id=mission.id,
            tier="semantic",
            content=(
                f"Mission: {title}\n"
                f"Decision: {decision.decision}\n"
                f"Summary: {mission.executive_summary or ''}"
            ),
        )
        self.session.add(memory)
        await self.session.flush()
        await self._set_status(ms.COMPLETED)
        await self.emit("memory.saved", {"memoryId": str(memory.id)})
        await self.emit(
            "mission.completed",
            {
                "status": ms.COMPLETED,
                "summary": mission.executive_summary,
                "decision": decision.model_dump(by_alias=True),
            },
        )
        await self.session.commit()
