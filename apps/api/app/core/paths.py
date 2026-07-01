"""Filesystem locations for local, per-user state (DB, AI config).

Used by both the dev server and the bundled desktop app so they read/write the
same place regardless of where the process was launched from.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def user_data_dir() -> Path:
    """A per-user, writable directory for BACHU's local files. Created on demand."""
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    target = base / "BACHU"
    target.mkdir(parents=True, exist_ok=True)
    return target
