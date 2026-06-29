# Dev Setup

## Prerequisites

- **Node ≥ 20** and **pnpm ≥ 10** (`corepack enable` provides pnpm).
- **Python 3.11+**.
- **Postgres** — either Docker (compose provides one) or a Supabase project.
- Optional: **Docker** + Docker Compose for the containerized flow.

## Option A — Local (recommended for development)

```bash
# 1) Install JS deps (root)
pnpm install

# 2) Start Postgres (local, pgvector-ready) — or skip and use Supabase
docker compose -f docker/docker-compose.yml up -d db

# 3) Env files
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env.local
#   -> set DATABASE_URL in apps/api/.env
#      local docker:  postgresql+asyncpg://postgres:postgres@localhost:5432/bachu
#      Supabase:      postgresql+asyncpg://postgres:[PWD]@db.<ref>.supabase.co:5432/postgres

# 4) Python env + API deps
cd apps/api && python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]" && cd ../..
#   Windows: .venv\Scripts\activate

# 5) Migrate
pnpm api:migrate            # alembic upgrade head

# 6) Run (two terminals)
pnpm api:dev                          # API  → http://localhost:8000/docs
pnpm --filter @bachu/web dev          # Web  → http://localhost:3000
```

Or run the one-shot bootstrap: `bash scripts/bootstrap.sh` (or `pwsh scripts/bootstrap.ps1`).

## Option B — Everything in Docker

```bash
cp .env.example .env        # optional overrides
docker compose -f docker/docker-compose.yml up --build
# web → http://localhost:3000   api → http://localhost:8000   db → localhost:5432
```

The API container runs `alembic upgrade head` before serving.

## Verify the vertical slice

1. Open http://localhost:3000 → landing → **Open the app**.
2. Dashboard shows a **System status** panel: Web ✓, API ✓, Database ✓.
3. Create an organization → it persists and appears in the list.
4. API docs at http://localhost:8000/docs; try `GET /api/v1/health/ready`.

## Common tasks

```bash
pnpm lint          # turbo: eslint across JS packages
pnpm typecheck     # turbo: tsc --noEmit
pnpm build         # turbo: build web (+ package checks)
pnpm format        # prettier write
bash scripts/check.sh   # everything CI runs, locally

# API only
cd apps/api
ruff check . && ruff format --check . && mypy app && pytest
alembic revision --autogenerate -m "message"   # new migration
```

## Troubleshooting

- **DB shows "degraded"/"not ready"** → `DATABASE_URL` wrong or Postgres not up.
  The app stays usable; fix the URL or start the `db` service.
- **CORS errors in the browser** → set `CORS_ORIGINS` in `apps/api/.env` to include
  `http://localhost:3000`.
- **Fonts fail to fetch on an offline build** → `next/font/google` needs network at
  build time; build with connectivity (CI has it).
- **pnpm can't find a workspace package** → run `pnpm install` at the repo root so
  `workspace:*` links resolve.
