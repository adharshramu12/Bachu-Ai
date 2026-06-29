"""In-process human-approval gating.

The orchestrator runs as an async task in the API process, so a simple
per-mission ``asyncio.Event`` is enough to pause for human input and resume when
the approval endpoint resolves it. (Single-instance by design for Sprint 1 —
see docs/PROMPT_3_PLAN notes / sprint tech debt.)
"""

from __future__ import annotations

import asyncio
from typing import Any

_events: dict[str, asyncio.Event] = {}
_decisions: dict[str, dict[str, Any]] = {}


def register(mission_id: str) -> asyncio.Event:
    event = asyncio.Event()
    _events[mission_id] = event
    return event


def is_awaiting(mission_id: str) -> bool:
    return mission_id in _events


def resolve(mission_id: str, decision: dict[str, Any]) -> bool:
    """Called by the approval endpoint. Returns False if nothing is waiting."""
    event = _events.get(mission_id)
    if event is None:
        return False
    _decisions[mission_id] = decision
    event.set()
    return True


def take_decision(mission_id: str) -> dict[str, Any] | None:
    return _decisions.pop(mission_id, None)


def clear(mission_id: str) -> None:
    _events.pop(mission_id, None)
    _decisions.pop(mission_id, None)
