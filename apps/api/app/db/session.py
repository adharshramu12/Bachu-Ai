"""Async database engine and session management.

The engine is created lazily from settings so importing this module never opens
a connection (important for tests and Alembic). FastAPI resolves a session per
request via :func:`get_session`.

BACHU defaults to **local SQLite** (zero-setup, unlimited). For SQLite we create
the schema on startup via :func:`init_db`; Postgres/Supabase uses Alembic.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("db")

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def _is_sqlite(url: str) -> bool:
    return url.startswith("sqlite")


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        settings = get_settings()
        url = settings.database_url
        # Bound the time spent opening a connection so health/readiness probes
        # (and the first request after a cold DB) fail fast instead of hanging
        # when Postgres is unreachable. asyncpg accepts a `timeout` connect arg;
        # other drivers (e.g. aiosqlite) get no extra args.
        connect_args: dict[str, Any] = {}
        if "asyncpg" in url:
            connect_args["timeout"] = settings.db_connect_timeout_seconds
        _engine = create_async_engine(
            url,
            pool_pre_ping=True,
            echo=False,
            future=True,
            connect_args=connect_args,
        )
        if _is_sqlite(url):
            # SQLite enforces foreign keys only when asked to, per-connection.
            @event.listens_for(_engine.sync_engine, "connect")
            def _enable_sqlite_fks(dbapi_conn: Any, _record: Any) -> None:
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            bind=get_engine(),
            expire_on_commit=False,
            autoflush=False,
        )
    return _sessionmaker


async def init_db() -> None:
    """Create the schema for local SQLite so a fresh clone runs with zero setup.

    No-op on Postgres/Supabase — that path is owned by Alembic migrations
    (``pnpm api:migrate``), which manage indexes, constraints, and history.
    """
    settings = get_settings()
    if not _is_sqlite(settings.database_url):
        return
    import app.models  # noqa: F401 - import side effect: populate Base.metadata
    from app.db.base import Base

    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("sqlite_schema_ready", url=settings.database_url)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: yields a session and guarantees cleanup.

    The session is committed on success and rolled back on error by the caller's
    unit of work; here we only ensure the connection is returned to the pool.
    """
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def dispose_engine() -> None:
    global _engine
    if _engine is not None:
        await _engine.dispose()
        _engine = None
