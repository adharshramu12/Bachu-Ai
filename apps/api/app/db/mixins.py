"""Reusable SQLAlchemy 2.x mapped mixins.

Every table composes from these to get UUID PKs, audit timestamps, and an
optional soft-delete column without repetition. Column types are dialect-
agnostic (see :mod:`app.db.types`) so the same models run on local SQLite and on
Postgres/Supabase.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.types import GUID


class UUIDPrimaryKeyMixin:
    """UUID primary key, generated Python-side (``uuid.uuid4``) so it works on
    every backend without a DB function. On Postgres the production migrations
    additionally set ``gen_random_uuid()`` as a server default."""

    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Adds ``deleted_at``; rows are excluded by repositories rather than
    physically deleted, preserving history for later phases."""

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )


def org_fk_column() -> Mapped[uuid.UUID]:
    """Standard organization-scoping foreign key (cascade on org delete)."""
    return mapped_column(
        GUID,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
