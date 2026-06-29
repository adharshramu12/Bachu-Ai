from __future__ import annotations

from sqlalchemy import select

from app.models.organization import Organization
from app.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    model = Organization

    async def get_by_slug(self, slug: str) -> Organization | None:
        stmt = self._exclude_deleted(select(Organization).where(Organization.slug == slug))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
