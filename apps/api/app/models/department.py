from __future__ import annotations

import uuid

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class Department(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    """A functional unit within an organization. Behavior is added in Prompt 3;
    here it is a structural placeholder so missions/events can reference it."""

    __tablename__ = "departments"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    charter: Mapped[str | None] = mapped_column(Text, nullable=True)
