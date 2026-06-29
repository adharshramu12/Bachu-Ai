"""Organization service — the business-logic layer for the foundation's
vertical slice (create / list / get). Endpoints stay thin; rules live here.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, NotFoundError
from app.models.organization import Organization
from app.models.organization_settings import OrganizationSettings
from app.repositories.organization import OrganizationRepository
from app.schemas.organization import CreateOrganizationInput
from app.services.utils import slugify


class OrganizationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = OrganizationRepository(session)

    async def list(self, *, limit: int = 50, offset: int = 0) -> Sequence[Organization]:
        return await self.repo.list(limit=limit, offset=offset)

    async def get(self, organization_id: uuid.UUID) -> Organization:
        org = await self.repo.get(organization_id)
        if org is None:
            raise NotFoundError("Organization not found.")
        return org

    async def create(self, data: CreateOrganizationInput) -> Organization:
        slug = slugify(data.slug or data.name)
        if await self.repo.get_by_slug(slug) is not None:
            raise ConflictError(f"An organization with slug '{slug}' already exists.")

        org = Organization(name=data.name, slug=slug, description=data.description)
        org = await self.repo.add(org)

        # Create the 1:1 settings row alongside the org (single unit of work).
        self.session.add(OrganizationSettings(organization_id=org.id))

        await self.session.commit()
        await self.session.refresh(org)
        return org
