from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class Mission(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    """A goal given to an organization, plus the durable result of running it.

    The streamed timeline lives in ``events``; the final artifacts (plan,
    decision, summary, approval) are denormalized here for fast reads."""

    __tablename__ = "missions"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    goal: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default=text("'draft'"), index=True
    )

    # --- run results (populated by the orchestrator) ----------------------
    plan: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    final_decision: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    approval_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    approval_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
