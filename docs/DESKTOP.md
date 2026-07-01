# BACHU Desktop — single-binary app

Ship BACHU as **one double-click executable** that bundles the API, the web UI,
and a local SQLite database. End users need **no Python, no Node, and no database**.

## How it works

- The web UI is exported to static files (`apps/web/out`, via `NEXT_EXPORT=1`).
- FastAPI serves those files **and** the API from one process (`app/web_static.py`).
- [`run_app.py`](../apps/api/run_app.py) is the entry point: it sets local-first
  defaults (SQLite in your user-data dir, Ollama AI provider), starts the server
  on `http://127.0.0.1:8000`, and opens your browser.
- PyInstaller freezes it all into a single binary ([`bachu.spec`](../apps/api/bachu.spec)).

The database lives in a per-user, writable location:

| OS      | Path                                           |
| ------- | ---------------------------------------------- |
| Windows | `%LOCALAPPDATA%\BACHU\bachu.db`                |
| macOS   | `~/Library/Application Support/BACHU/bachu.db` |
| Linux   | `~/.local/share/BACHU/bachu.db`                |

## Build it

Prerequisites: Python 3.11+ with the API venv, Node + pnpm (build-time only).

```bash
# Windows
pwsh scripts/build-desktop.ps1

# macOS / Linux
bash scripts/build-desktop.sh
```

Output: `apps/api/dist/BACHU.exe` (Windows) or `apps/api/dist/BACHU` (macOS/Linux).
Double-click to run.

> Build the binary on the OS you want to ship — PyInstaller does not cross-compile.
> A GitHub Actions matrix can produce Windows/macOS/Linux binaries per release.

## Getting real AI in the desktop app

The app runs out of the box with a built-in **mock** (deterministic demo content).
For real AI, either:

- Install [Ollama](https://ollama.com), run `ollama pull llama3.1` — the app picks it
  up automatically (it's the default provider), or
- Set an environment variable before launching, e.g. `AI_PROVIDER=nvidia` and
  `NVIDIA_API_KEY=...` (also `openai`, `openrouter`, `anthropic`, `cerebras`).
