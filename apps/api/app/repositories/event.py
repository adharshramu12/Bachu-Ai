from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import delete, select

from app.models.event import Event
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository[Event]):
    model = Event

    async def list_by_mission(self, mission_id: uuid.UUID) -> Sequence[Event]:
        stmt = (
            select(Event)
            .where(Event.mission_id == mission_id)
            .order_by(Event.created_at.asc(), Event.id.asc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def delete_by_mission(self, mission_id: uuid.UUID) -> None:
        await self.session.execute(delete(Event).where(Event.mission_id == mission_id))
