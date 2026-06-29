"""FastAPI dependency wiring.

Typed `Annotated` aliases keep route signatures clean and make the dependency
graph explicit — the place to add auth/current-user in a later phase.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.mission_service import MissionService
from app.services.organization_service import OrganizationService

DbSession = Annotated[AsyncSession, Depends(get_session)]


def get_organization_service(session: DbSession) -> OrganizationService:
    return OrganizationService(session)


OrgServiceDep = Annotated[OrganizationService, Depends(get_organization_service)]


def get_mission_service(session: DbSession) -> MissionService:
    return MissionService(session)


MissionServiceDep = Annotated[MissionService, Depends(get_mission_service)]
