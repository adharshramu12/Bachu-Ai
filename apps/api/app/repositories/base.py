"""Generic async repository.

Keeps data-access in one place and uniformly excludes soft-deleted rows. Services
depend on repositories, not on the session directly — a seam the AI phase reuses.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _exclude_deleted(self, stmt: Select[tuple[ModelT]]) -> Select[tuple[ModelT]]:
        deleted_at = getattr(self.model, "deleted_at", None)
        if deleted_at is not None:
            stmt = stmt.where(deleted_at.is_(None))
        return stmt

    async def get(self, entity_id: uuid.UUID) -> ModelT | None:
        stmt = self._exclude_deleted(select(self.model).where(self.model.id == entity_id))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, *, limit: int = 50, offset: int = 0) -> Sequence[ModelT]:
        stmt = (
            self._exclude_deleted(select(self.model).order_by(self.model.created_at.desc()))
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def add(self, entity: ModelT) -> ModelT:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity
