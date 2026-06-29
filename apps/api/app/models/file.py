from __future__ import annotations

import uuid

from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, org_fk_column


class File(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    """Metadata for an object stored in Supabase Storage.

    We store only the bucket + object path here; bytes live in Supabase Storage.
    Upload flows are implemented in a later phase — this table makes the pattern
    ready (bucket/path/mime/size) without building the upload pipeline now."""

    __tablename__ = "files"

    organization_id: Mapped[uuid.UUID] = org_fk_column()
    bucket: Mapped[str] = mapped_column(String(120), nullable=False)
    path: Mapped[str] = mapped_column(String(1024), nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
