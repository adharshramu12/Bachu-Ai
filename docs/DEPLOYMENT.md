# Deployment — Foundation

What ships and how. Target-state operations: [vision/DEPLOYMENT.md](vision/DEPLOYMENT.md).

## Artifacts

| Unit | Image / target                          | Notes                                    |
| ---- | --------------------------------------- | ---------------------------------------- |
| Web  | `docker/web.Dockerfile` (Node 22, pnpm) | or deploy to Vercel directly             |
| API  | `docker/api.Dockerfile` (Python 3.11)   | runs `alembic upgrade head` then Uvicorn |
| DB   | **Supabase Postgres** (managed)         | local dev uses the compose `db` service  |

> The Dockerfiles and compose were authored and reviewed but **not built in the
> environment where the foundation was generated** (no Docker daemon there).
> Validate `docker compose up --build` on a machine with Docker before relying on
> the images in CI/CD.

## Environments

| Env   | DB                       | Notes                                                       |
| ----- | ------------------------ | ----------------------------------------------------------- |
| local | compose `db` or Supabase | `ENVIRONMENT=local`, `LOG_FORMAT=console`                   |
| dev   | Supabase (dev project)   | preview deploys                                             |
| prod  | Supabase (prod project)  | `ENVIRONMENT=prod`, `LOG_FORMAT=json`, secrets via platform |

Config is 12-factor: every value comes from env (`apps/api/app/core/config.py`,
`apps/web/src/lib/env.ts`). Secrets are never committed; `.env*` is gitignored.

## Recommended hosting (foundation → product)

- **Web:** Vercel (first-class Next.js) — set `NEXT_PUBLIC_API_BASE_URL`.
- **API:** a container host (Fly.io / Railway / Render / Cloud Run).
- **DB/Storage:** Supabase (Postgres + Storage).

## CI/CD

`.github/workflows/ci.yml` runs on push/PR with two jobs:

- **web:** `pnpm install` → format check → lint → typecheck → build.
- **api:** `pip install -e .[dev]` → `ruff check` → `ruff format --check` →
  `mypy app` → `pytest`.

CD is intentionally not wired in the foundation. Add a deploy job (Vercel deploy
hook + container build/push) once a hosting target is chosen.

## Migrations in deployment

- Local/compose: API container applies migrations on boot.
- Prod: run `alembic upgrade head` as a **separate release step** (not on every
  instance start) before rolling out new app instances.

## Health checks for orchestrators

- API liveness: `GET /api/v1/health` (200).
- API readiness: `GET /api/v1/health/ready` (reports DB).
- Web: `GET /health`.

## Scaling notes (later)

Stateless web/API scale horizontally; Postgres is managed by Supabase. The
modular-monolith API can be split along service boundaries (orchestration,
realtime) when the AI phase adds load — see the vision docs.
