"""Application factory.

`create_app()` builds and configures the FastAPI instance; `app` is the ASGI
entrypoint used by Uvicorn (`uvicorn app.main:app`).
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.api.v1.ws import router as ws_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    settings = get_settings()
    get_logger("startup").info(
        "api_starting",
        service=settings.service_name,
        version=settings.version,
        environment=settings.environment,
    )
    # Local SQLite: create the schema on first boot (zero-setup). No-op on Postgres.
    from app.db.session import init_db

    await init_db()
    yield
    # Lazily-imported to avoid opening the engine at module import time.
    from app.db.session import dispose_engine
    from app.services.bus import close_event_bus

    await close_event_bus()
    await dispose_engine()
    get_logger("shutdown").info("api_stopped")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="BACHU API",
        version=settings.version,
        summary="Foundation API for BACHU — The First Living Organization Platform.",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url=None,
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router)
    app.include_router(ws_router)

    # Serve the exported web UI from this process (single-binary desktop build).
    # When a bundled UI is present, "/" is the app; otherwise expose a small
    # JSON index for the split dev/deploy setup.
    from app.web_static import mount_frontend

    if not mount_frontend(app):

        @app.get("/", tags=["meta"])
        async def root() -> dict[str, object]:
            return {
                "ok": True,
                "data": {
                    "service": settings.service_name,
                    "version": settings.version,
                    "docs": "/docs",
                    "health": "/api/v1/health",
                },
            }

    return app


app = create_app()
