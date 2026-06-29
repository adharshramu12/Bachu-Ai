"""mission run result columns

Revision ID: 0002_mission_run
Revises: 0001_initial
Create Date: 2026-06-29

Adds the columns the orchestrator writes when running a mission. The streamed
timeline continues to live in `events`; mission memory in `memories`.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_mission_run"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "missions", sa.Column("plan", postgresql.JSONB(astext_type=sa.Text()), nullable=True)
    )
    op.add_column(
        "missions",
        sa.Column("final_decision", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column("missions", sa.Column("executive_summary", sa.Text(), nullable=True))
    op.add_column("missions", sa.Column("approval_status", sa.String(length=32), nullable=True))
    op.add_column("missions", sa.Column("approval_note", sa.Text(), nullable=True))
    op.add_column("missions", sa.Column("error", sa.Text(), nullable=True))


def downgrade() -> None:
    for col in (
        "error",
        "approval_note",
        "approval_status",
        "executive_summary",
        "final_decision",
        "plan",
    ):
        op.drop_column("missions", col)
