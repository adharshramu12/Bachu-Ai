"""Single-binary entrypoint for the BACHU desktop app.

One process serves the API **and** the exported web UI, then opens the browser.
PyInstaller freezes this into a double-click ``.exe`` (Windows) / app (macOS) that
needs no Python, Node, or database install — it runs fully local on SQLite and
falls back to a mock model until Ollama or an API key is configured.
"""

from __future__ import annotations

import os
import threading
import webbrowser

from app.core.paths import user_data_dir

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8000"))
URL = f"http://{HOST}:{PORT}"


# Defaults so a fresh double-click just works (real env vars still take priority).
_db = (user_data_dir() / "bachu.db").as_posix()
os.environ.setdefault("DATABASE_URL", f"sqlite+aiosqlite:///{_db}")
os.environ.setdefault("AI_PROVIDER", "ollama")
os.environ.setdefault("LOG_FORMAT", "console")
os.environ.setdefault("CORS_ORIGINS", URL)

# Import AFTER env is set — settings are read at import time.
import uvicorn  # noqa: E402

from app.main import app  # noqa: E402


def _open_browser() -> None:
    webbrowser.open(URL)


def main() -> None:
    print(f"\n  BACHU is starting at {URL}\n  (close this window to stop)\n")
    threading.Timer(1.5, _open_browser).start()
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")


if __name__ == "__main__":
    main()
