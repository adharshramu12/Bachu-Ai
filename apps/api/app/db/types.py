"""Dialect-agnostic column types.

BACHU runs on **local SQLite by default** (zero-setup, unlimited) and on
Postgres/Supabase in production. These types render the right thing per dialect
so the same models work on both:

- ``GUID``     → native ``UUID`` on PostgreSQL, ``CHAR(32)`` on SQLite.
- ``JSONType`` → ``JSONB`` on PostgreSQL, generic ``JSON`` (TEXT) on SQLite.
"""

from __future__ import annotations

from sqlalchemy import JSON, Uuid
from sqlalchemy.dialects.postgresql import JSONB

# UUID primary/foreign keys. ``as_uuid=True`` keeps Python-side values as
# ``uuid.UUID`` on every backend.
GUID = Uuid(as_uuid=True)

# JSON document columns. JSONB on Postgres (indexable), plain JSON on SQLite.
JSONType = JSON().with_variant(JSONB(), "postgresql")
