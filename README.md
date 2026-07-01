<div align="center">

# BACHU

**An AI organization, not a chatbot.**

Give it a goal. A CEO plans it, five specialist executives research and reason about it
in parallel, they debate it out loud, and the CEO decides — live, streamed, and grounded
in real citations you can click.

[![CI](https://github.com/adharshramu12/Bachu-Ai/actions/workflows/ci.yml/badge.svg)](https://github.com/adharshramu12/Bachu-Ai/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Node](https://img.shields.io/badge/node-%E2%89%A520-339933?logo=node.js&logoColor=white)](package.json)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](apps/api/pyproject.toml)

</div>

---

## What it actually does

Most "multi-agent" tools are one model wearing different hats in a loop. BACHU runs an
actual organization:

- **A CEO plans the mission** and briefs each department on what to look into.
- **Five departments — CTO, Finance, Marketing, Legal, Research — reason in parallel**,
  each with a distinct senior persona and its own research grounding, not a shared generic
  prompt.
- **A Knowledge Router gives every role only the sources appropriate to its job**: Research
  gets arXiv, GitHub, and Hacker News on top of the web; Finance and Legal stick to the
  general web; every source is quality-tiered (official/academic vs. community) so
  conflicting evidence can be weighed, not just averaged.
- **A real boardroom debate follows** — every department gets a seat, arguments name and
  rebut specific peers across up to three rounds, and the CEO can close the debate early
  once positions converge instead of running it to a fixed length.
- **The CEO decides**, a plain-prose executive report streams live, and a human approves,
  requests a revision, or rejects — the mission only completes after that checkpoint.

Every step above streams over a WebSocket as it happens, so you watch the organization
think in real time rather than wait for a final answer.

## Runs on your model

Pluggable providers, switchable from an in-app Settings page — no code changes, no
redeploy:

| Provider                                                | Notes                                                               |
| ------------------------------------------------------- | ------------------------------------------------------------------- |
| **Ollama**                                              | Local, free, default. `ollama pull llama3.1` and you're running.    |
| **OpenAI, Anthropic, NVIDIA NIM, OpenRouter, Cerebras** | Bring your own key.                                                 |
| **Demo mode**                                           | Deterministic offline output — no model, no key, for trying the UI. |

If the configured provider isn't reachable, BACHU falls back to demo mode automatically
rather than failing the mission.

## Quickstart

No Docker, no Postgres, no cloud account required — SQLite is the default local database.

```bash
git clone https://github.com/adharshramu12/Bachu-Ai.git && cd Bachu-Ai
pnpm install

cd apps/api && python -m venv .venv
.venv/Scripts/activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]" && cd ../..

pnpm api:dev                      # API   → http://localhost:8000/docs
pnpm --filter @bachu/web dev      # Web   → http://localhost:3000
```

Open `http://localhost:3000`, create an organization, give it a mission, hit **Start**.
With nothing else configured, it runs immediately in demo mode; add an Ollama or cloud
key under **Settings** to run it for real.

Want a single double-click executable instead (no Node, no Python, no terminal)? See
[`docs/DESKTOP.md`](docs/DESKTOP.md).

## Architecture

```
apps/
  web/                   Next.js 15 app — dashboard, mission runner, boardroom UI, settings
  api/
    app/services/
      orchestrator.py    Mission lifecycle: plan → parallel departments → debate → decide
      ai/                Provider abstraction (Ollama/OpenAI/NVIDIA/OpenRouter/Anthropic/Cerebras)
      knowledge/         Knowledge Router — role-restricted, tiered research adapters
packages/
  types/                 Shared domain + API contract types (source of truth for both apps)
  shared/                Constants + API route registry
  ui/                    Design-system primitives
```

## Stack

**Web** — Next.js 15 · React 19 · TypeScript · Tailwind v4 · Framer Motion · TanStack Query
**API** — FastAPI · Python 3.11 · Pydantic v2 · SQLAlchemy 2.x · Alembic · structlog
**Data** — SQLite by default (zero setup) · Postgres/Supabase for production
**Research** — DuckDuckGo, Wikipedia, arXiv, GitHub, Hacker News — all free, no API keys
**Tooling** — pnpm + Turborepo · ruff + mypy · GitHub Actions CI

## Status

Actively developed, pre-1.0. Shipped: real multi-provider AI, the full boardroom debate
engine, the per-role Knowledge Router, an in-app AI Settings page, and a single-binary
desktop build. In progress: organizational memory that carries context across missions,
post-approval task delegation, and a verification/lessons-learned closing step.

## Contributing

Issues and PRs are welcome. Every PR runs the same checks defined in
[`.github/workflows/ci.yml`](.github/workflows/ci.yml) — format, lint, typecheck, and
build for the web app; ruff, mypy, and pytest for the API — so running those locally
before pushing saves a round trip.

## License

[MIT](LICENSE) — see the license file for the full text.
