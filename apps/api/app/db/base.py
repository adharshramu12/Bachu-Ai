"""Declarative base with a deterministic constraint naming convention.

A naming convention is essential so Alembic autogenerate produces stable,
predictable migration names across machines.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    if TYPE_CHECKING:
        # Every concrete model defines these via UUIDPrimaryKeyMixin /
        # TimestampMixin. Declaring them here (type-check time only — no runtime
        # mapping effect) lets generic repositories reference id/created_at in a
        # type-safe way without per-model casts.
        id: Mapped[uuid.UUID]
        created_at: Mapped[datetime]
