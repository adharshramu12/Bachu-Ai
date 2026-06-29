"""Health & readiness endpoints.

- ``/health``      liveness — is the process up?
- ``/health/ready`` readiness — are dependencies (DB) reachable?
- ``/health/db``    explicit DB connectivity probe (the foundation's
                    minimal vertical slice down to Postgres).
"""

from __future__ import annotations

import time

from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import DbSession
from app.core.config import get_settings
from app.schemas.base import Ok, ok
from app.schemas.health import HealthStatus, ReadinessCheck, ReadinessStatus

router = APIRouter(prefix="/health", tags=["health"])

_START_MONOTONIC = time.monotonic()


@router.get("", response_model=Ok[HealthStatus])
async def health() -> Ok[HealthStatus]:
    settings = get_settings()
    return ok(
        HealthStatus(
            service=settings.service_name,
            version=settings.version,
            environment=settings.environment,
            uptime_seconds=round(time.monotonic() - _START_MONOTONIC, 3),
        )
    )


async def _check_database(session: DbSession) -> ReadinessCheck:
    try:
        await session.execute(text("SELECT 1"))
        return ReadinessCheck(name="database", ok=True)
    except Exception as exc:  # noqa: BLE001 - report any failure as not-ready
        return ReadinessCheck(name="database", ok=False, detail=str(exc))


@router.get("/ready", response_model=Ok[ReadinessStatus])
async def readiness(session: DbSession) -> Ok[ReadinessStatus]:
    checks = [await _check_database(session)]
    overall = "ready" if all(c.ok for c in checks) else "degraded"
    return ok(ReadinessStatus(status=overall, checks=checks))


@router.get("/db", response_model=Ok[ReadinessCheck])
async def database_check(session: DbSession) -> Ok[ReadinessCheck]:
    return ok(await _check_database(session))
