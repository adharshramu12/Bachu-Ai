"""Mission service — CRUD + lifecycle control for the Sprint 1 slice.

Thin business layer over the repositories. Starting a mission resets its run
state, clears the prior event timeline, and launches the orchestrator in the
background (see app/services/orchestrator.py)."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, NotFoundError
from app.models.mission import Mission
from app.repositories.event import EventRepository
from app.repositories.mission import MissionRepository
from app.repositories.organization import OrganizationRepository
from app.schemas.mission import CreateMissionInput
from app.services import checkpoints
from app.services import mission_status as ms
from app.services.orchestrator import launch

# Statuses from which a (re)run may be launched.
_STARTABLE = {ms.DRAFT, ms.COMPLETED, ms.FAILED, ms.REJECTED}


class MissionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = MissionRepository(session)
        self.org_repo = OrganizationRepository(session)
        self.events = EventRepository(session)

    async def create(self, organization_id: uuid.UUID, data: CreateMissionInput) -> Mission:
        if await self.org_repo.get(organization_id) is None:
            raise NotFoundError("Organization not found.")
        mission = Mission(
            organization_id=organization_id,
            title=data.title,
            goal=data.goal or data.title,
            status=ms.DRAFT,
        )
        mission = await self.repo.add(mission)
        await self.session.commit()
        await self.session.refresh(mission)
        return mission

    async def get(self, mission_id: uuid.UUID) -> Mission:
        mission = await self.repo.get(mission_id)
        if mission is None:
            raise NotFoundError("Mission not found.")
        return mission

    async def list_by_org(self, organization_id: uuid.UUID) -> Sequence[Mission]:
        return await self.repo.list_by_org(organization_id)

    async def start(self, mission_id: uuid.UUID) -> Mission:
        mission = await self.get(mission_id)
        if mission.status not in _STARTABLE:
            raise ConflictError(f"Mission is already in progress (status: {mission.status}).")

        # Fresh run: clear prior timeline + reset result fields.
        await self.events.delete_by_mission(mission_id)
        mission.status = ms.QUEUED
        mission.plan = None
        mission.final_decision = None
        mission.executive_summary = None
        mission.approval_status = None
        mission.approval_note = None
        mission.error = None
        await self.session.commit()
        await self.session.refresh(mission)

        launch(mission_id)
        return mission

    async def submit_approval(self, mission_id: uuid.UUID, action: str, note: str | None) -> None:
        await self.get(mission_id)  # 404 if missing
        resolved = checkpoints.resolve(str(mission_id), {"action": action, "note": note})
        if not resolved:
            raise ConflictError("Mission is not awaiting approval.")

    async def timeline(self, mission_id: uuid.UUID) -> list[dict[str, Any]]:
        await self.get(mission_id)
        events = await self.events.list_by_mission(mission_id)
        return [dict(e.payload) for e in events]
