"""Mission lifecycle status constants (mirrored in packages/types enums)."""

from __future__ import annotations

DRAFT = "draft"
QUEUED = "queued"
PLANNING = "planning"
EXECUTING = "executing"
DEBATING = "debating"
REVISING = "revising"
AWAITING_APPROVAL = "awaiting_approval"
COMPLETED = "completed"
REJECTED = "rejected"
FAILED = "failed"

TERMINAL = {COMPLETED, REJECTED, FAILED}
