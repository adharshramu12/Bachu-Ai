from __future__ import annotations

from typing import Literal

from app.schemas.base import CamelModel


class HealthStatus(CamelModel):
    status: Literal["ok"] = "ok"
    service: str
    version: str
    environment: str
    uptime_seconds: float


class ReadinessCheck(CamelModel):
    name: str
    ok: bool
    detail: str | None = None


class ReadinessStatus(CamelModel):
    status: Literal["ready", "degraded"]
    checks: list[ReadinessCheck]
