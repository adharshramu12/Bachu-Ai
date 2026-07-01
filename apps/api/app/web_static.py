"""Serve the exported web UI from the API process.

For the single-binary desktop build, there is no separate Next.js server — the
frontend is exported to static files (``apps/web/out``) and served by FastAPI so
one process (one ``.exe``) delivers the whole app. This is a no-op when no
bundled UI is present (e.g. normal split dev with ``pnpm dev``).
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.logging import get_logger

logger = get_logger("web")


def _frontend_dir() -> Path | None:
    """Locate the exported static UI, in dev or inside a PyInstaller bundle."""
    candidates: list[Path] = []
    bundle = getattr(sys, "_MEIPASS", None)  # set when frozen by PyInstaller
    if bundle:
        candidates.append(Path(bundle) / "web")
    # Running from source: serve the export if it's been built.
    candidates.append(Path(__file__).resolve().parents[2] / "web" / "out")
    for candidate in candidates:
        if candidate.is_dir() and (candidate / "index.html").exists():
            return candidate
    return None


def mount_frontend(app: FastAPI) -> bool:
    """Mount the static UI at ``/`` if present. Returns True when mounted.

    Must be called AFTER the API and WebSocket routers so ``/api`` and ``/ws``
    keep priority; ``html=True`` resolves directory requests to ``index.html``.
    """
    web = _frontend_dir()
    if web is None:
        return False
    app.mount("/", StaticFiles(directory=str(web), html=True), name="web")
    logger.info("frontend_mounted", path=str(web))
    return True
