from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class KnowledgeNode(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    """Knowledge-graph node. Structure only in the foundation — graph reasoning
    and traversal land in a later phase."""

    __tablename__ = "knowledge_nodes"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    props: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )


class KnowledgeEdge(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Directed, typed relationship between two knowledge nodes."""

    __tablename__ = "knowledge_edges"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    src_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("knowledge_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    dst_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("knowledge_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(80), nullable=False)
    props: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
