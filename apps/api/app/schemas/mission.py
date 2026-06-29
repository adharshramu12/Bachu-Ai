from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import Field

from app.schemas.base import CamelModel


class MissionOut(CamelModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    title: str
    goal: str | None
    status: str
    plan: dict[str, Any] | None
    final_decision: dict[str, Any] | None
    executive_summary: str | None
    approval_status: str | None
    approval_note: str | None
    error: str | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class CreateMissionInput(CamelModel):
    title: str = Field(min_length=1, max_length=200)
    goal: str | None = Field(default=None, max_length=4000)


class ApprovalInput(CamelModel):
    action: Literal["approve", "reject", "revise"]
    note: str | None = Field(default=None, max_length=2000)
