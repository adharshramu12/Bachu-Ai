from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column
from app.db.types import GUID, JSONType


class Event(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Append-only event record. The full event-sourced spine (see
    docs/vision/EVENT_BUS.md) is a later phase; this table establishes the shape
    so nothing has to be migrated away later. No soft-delete: events are facts."""

    __tablename__ = "events"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    mission_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID,
        ForeignKey("missions.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
