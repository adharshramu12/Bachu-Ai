"""Mission endpoints — create, list, get, start, approve, timeline.

Commands (start/approval) are async: they return 202 and the client observes
progress over the WebSocket (see ws.py)."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, status

from app.api.deps import MissionServiceDep
from app.schemas.base import Ok, ok
from app.schemas.mission import ApprovalInput, CreateMissionInput, MissionOut

router = APIRouter(tags=["missions"])


@router.post(
    "/organizations/{organization_id}/missions",
    response_model=Ok[MissionOut],
    status_code=status.HTTP_201_CREATED,
)
async def create_mission(
    organization_id: uuid.UUID, payload: CreateMissionInput, service: MissionServiceDep
) -> Ok[MissionOut]:
    mission = await service.create(organization_id, payload)
    return ok(MissionOut.model_validate(mission))


@router.get("/organizations/{organization_id}/missions", response_model=Ok[list[MissionOut]])
async def list_missions(
    organization_id: uuid.UUID, service: MissionServiceDep
) -> Ok[list[MissionOut]]:
    missions = await service.list_by_org(organization_id)
    return ok([MissionOut.model_validate(m) for m in missions])


@router.get("/missions/{mission_id}", response_model=Ok[MissionOut])
async def get_mission(mission_id: uuid.UUID, service: MissionServiceDep) -> Ok[MissionOut]:
    mission = await service.get(mission_id)
    return ok(MissionOut.model_validate(mission))


@router.post(
    "/missions/{mission_id}/start",
    response_model=Ok[MissionOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def start_mission(mission_id: uuid.UUID, service: MissionServiceDep) -> Ok[MissionOut]:
    mission = await service.start(mission_id)
    return ok(MissionOut.model_validate(mission))


@router.post(
    "/missions/{mission_id}/approval",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=Ok[dict[str, Any]],
)
async def approve_mission(
    mission_id: uuid.UUID, payload: ApprovalInput, service: MissionServiceDep
) -> Ok[dict[str, Any]]:
    await service.submit_approval(mission_id, payload.action, payload.note)
    return ok({"accepted": True})


@router.get("/missions/{mission_id}/timeline", response_model=Ok[list[dict[str, Any]]])
async def mission_timeline(
    mission_id: uuid.UUID, service: MissionServiceDep
) -> Ok[list[dict[str, Any]]]:
    events = await service.timeline(mission_id)
    return ok(events)
