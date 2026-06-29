from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field

from app.schemas.base import CamelModel


class OrganizationOut(CamelModel):
    id: uuid.UUID
    owner_id: uuid.UUID | None
    name: str
    slug: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class CreateOrganizationInput(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str | None = Field(default=None, max_length=80)
    description: str | None = Field(default=None, max_length=2000)
