from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import select

from app.models.memory import Memory
from app.repositories.base import BaseRepository


class MemoryRepository(BaseRepository[Memory]):
    model = Memory

    async def list_by_org(self, organization_id: uuid.UUID, *, limit: int = 50) -> Sequence[Memory]:
        stmt = self._exclude_deleted(
            select(Memory)
            .where(Memory.organization_id == organization_id)
            .order_by(Memory.created_at.desc())
        ).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
