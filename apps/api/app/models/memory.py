from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String, Text, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class Memory(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    """Organizational memory record.

    NOTE: the pgvector ``embedding`` column and similarity search are
    intentionally deferred to a later phase. The content/tier columns exist now
    so memory capture can begin without a schema rewrite when vectors arrive.
    """

    __tablename__ = "memories"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    mission_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("missions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    tier: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'episodic'"))
    content: Mapped[str] = mapped_column(Text, nullable=False)
