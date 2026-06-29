"""initial foundation schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-28

Creates the foundation tables. Constraint/index names follow the metadata
naming convention in app/db/base.py so a later `alembic revision --autogenerate`
produces an empty diff against the models.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _id_column() -> sa.Column:
    return sa.Column(
        "id",
        postgresql.UUID(as_uuid=True),
        server_default=sa.text("gen_random_uuid()"),
        nullable=False,
    )


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    ]


def _deleted_at() -> sa.Column:
    return sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True)


def upgrade() -> None:
    # gen_random_uuid() lives in pgcrypto (available on Supabase).
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    # --- users ------------------------------------------------------------
    op.create_table(
        "users",
        _id_column(),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=True),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # --- organizations ----------------------------------------------------
    op.create_table(
        "organizations",
        _id_column(),
        sa.Column("owner_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status", sa.String(length=32), server_default=sa.text("'active'"), nullable=False
        ),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_organizations"),
        sa.ForeignKeyConstraint(
            ["owner_id"], ["users.id"], name="fk_organizations_owner_id_users", ondelete="SET NULL"
        ),
    )
    op.create_index("ix_organizations_owner_id", "organizations", ["owner_id"])
    op.create_index("ix_organizations_slug", "organizations", ["slug"], unique=True)

    # --- organization_settings -------------------------------------------
    op.create_table(
        "organization_settings",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "settings",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_organization_settings"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_organization_settings_organization_id_organizations",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_organization_settings_organization_id",
        "organization_settings",
        ["organization_id"],
        unique=True,
    )

    # --- departments ------------------------------------------------------
    op.create_table(
        "departments",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("charter", sa.Text(), nullable=True),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_departments"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_departments_organization_id_organizations",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_departments_organization_id", "departments", ["organization_id"])

    # --- missions ---------------------------------------------------------
    op.create_table(
        "missions",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("goal", sa.Text(), nullable=True),
        sa.Column(
            "status", sa.String(length=32), server_default=sa.text("'draft'"), nullable=False
        ),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_missions"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_missions_organization_id_organizations",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_missions_organization_id", "missions", ["organization_id"])
    op.create_index("ix_missions_status", "missions", ["status"])

    # --- events -----------------------------------------------------------
    op.create_table(
        "events",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mission_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("type", sa.String(length=80), nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_events"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_events_organization_id_organizations",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["mission_id"],
            ["missions.id"],
            name="fk_events_mission_id_missions",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_events_organization_id", "events", ["organization_id"])
    op.create_index("ix_events_mission_id", "events", ["mission_id"])
    op.create_index("ix_events_type", "events", ["type"])

    # --- memories ---------------------------------------------------------
    op.create_table(
        "memories",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mission_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "tier", sa.String(length=32), server_default=sa.text("'episodic'"), nullable=False
        ),
        sa.Column("content", sa.Text(), nullable=False),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_memories"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_memories_organization_id_organizations",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["mission_id"],
            ["missions.id"],
            name="fk_memories_mission_id_missions",
            ondelete="SET NULL",
        ),
    )
    op.create_index("ix_memories_organization_id", "memories", ["organization_id"])
    op.create_index("ix_memories_mission_id", "memories", ["mission_id"])

    # --- knowledge_nodes --------------------------------------------------
    op.create_table(
        "knowledge_nodes",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("type", sa.String(length=80), nullable=False),
        sa.Column("label", sa.String(length=255), nullable=True),
        sa.Column(
            "props",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_knowledge_nodes"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_knowledge_nodes_organization_id_organizations",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_knowledge_nodes_organization_id", "knowledge_nodes", ["organization_id"])
    op.create_index("ix_knowledge_nodes_type", "knowledge_nodes", ["type"])

    # --- knowledge_edges --------------------------------------------------
    op.create_table(
        "knowledge_edges",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("src_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("dst_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("type", sa.String(length=80), nullable=False),
        sa.Column(
            "props",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_knowledge_edges"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_knowledge_edges_organization_id_organizations",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["src_id"],
            ["knowledge_nodes.id"],
            name="fk_knowledge_edges_src_id_knowledge_nodes",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["dst_id"],
            ["knowledge_nodes.id"],
            name="fk_knowledge_edges_dst_id_knowledge_nodes",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_knowledge_edges_organization_id", "knowledge_edges", ["organization_id"])
    op.create_index("ix_knowledge_edges_src_id", "knowledge_edges", ["src_id"])
    op.create_index("ix_knowledge_edges_dst_id", "knowledge_edges", ["dst_id"])

    # --- files ------------------------------------------------------------
    op.create_table(
        "files",
        _id_column(),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bucket", sa.String(length=120), nullable=False),
        sa.Column("path", sa.String(length=1024), nullable=False),
        sa.Column("mime_type", sa.String(length=160), nullable=True),
        sa.Column("size_bytes", sa.BigInteger(), nullable=True),
        sa.Column("uploaded_by", postgresql.UUID(as_uuid=True), nullable=True),
        *_timestamps(),
        _deleted_at(),
        sa.PrimaryKeyConstraint("id", name="pk_files"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_files_organization_id_organizations",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["uploaded_by"], ["users.id"], name="fk_files_uploaded_by_users", ondelete="SET NULL"
        ),
    )
    op.create_index("ix_files_organization_id", "files", ["organization_id"])


def downgrade() -> None:
    for table in (
        "files",
        "knowledge_edges",
        "knowledge_nodes",
        "memories",
        "events",
        "missions",
        "departments",
        "organization_settings",
        "organizations",
        "users",
    ):
        op.drop_table(table)
