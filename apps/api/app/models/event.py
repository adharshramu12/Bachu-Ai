from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class Event(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Append-only event record. The full event-sourced spine (see
    docs/vision/EVENT_BUS.md) is a later phase; this table establishes the shape
    so nothing has to be migrated away later. No soft-delete: events are facts."""

    __tablename__ = "events"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    mission_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("missions.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
