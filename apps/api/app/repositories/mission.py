from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import select

from app.models.mission import Mission
from app.repositories.base import BaseRepository


class MissionRepository(BaseRepository[Mission]):
    model = Mission

    async def list_by_org(
        self, organization_id: uuid.UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Mission]:
        stmt = (
            self._exclude_deleted(
                select(Mission)
                .where(Mission.organization_id == organization_id)
                .order_by(Mission.created_at.desc())
            )
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
