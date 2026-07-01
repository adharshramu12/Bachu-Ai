<div align="center">

# BACHU

**The First Living Organization Platform**

Create intelligent organizations that will think, collaborate, debate, remember, and evolve.

_This repository is the production **foundation** — the AI orchestration layer is the next phase._

</div>

---

## What this is

A clean, production-grade monorepo foundation: a Next.js web shell, a FastAPI
service, a Supabase-backed schema, a fully typed contract between them, and the
tooling (Docker, CI, lint/format/typecheck/test) a real startup expects — built
so the AI system can be added **without refactoring the foundation**.

> Intelligence (agents, debate, memory reasoning, knowledge graph) is intentionally
> **not** built yet. See [`docs/NEXT_STEPS.md`](docs/NEXT_STEPS.md).

## Stack

**Web:** Next.js 15 · React 19 · TypeScript · Tailwind v4 · shadcn/ui · Framer Motion · Zustand · TanStack Query · Zod · React Hook Form · Lucide
**API:** FastAPI · Python 3.11 · Pydantic v2 · SQLAlchemy 2.x · Alembic · Uvicorn · structlog
**Data:** Supabase Postgres (only) · Storage-ready · pgvector/RLS-ready
**Infra:** pnpm + Turborepo · Docker · GitHub Actions

## Structure

```
apps/
  web/      Next.js app (landing, app shell, dashboard, org & mission shells)
  api/      FastAPI service (health, organizations, ws skeleton, ai skeleton)
packages/
  config/   shared TypeScript base config (tsconfig)
  types/    shared domain + API contract types
  shared/   constants + API route registry
  ui/       design-system primitives (cn, Logo)
  prompts/  prompt registry — placeholder for the AI phase
docker/  ·  .github/workflows/  ·  scripts/  ·  docs/  (+ docs/vision north-star spec)
```

## Quickstart

```bash
pnpm install
docker compose -f docker/docker-compose.yml up -d db      # or use Supabase
cp apps/api/.env.example apps/api/.env                      # set DATABASE_URL
cp apps/web/.env.example apps/web/.env.local
pnpm api:migrate
pnpm api:dev                          # API → http://localhost:8000/docs
pnpm --filter @bachu/web dev          # Web → http://localhost:3000
```

Full guide: [`docs/DEV_SETUP.md`](docs/DEV_SETUP.md). One-shot: `bash scripts/bootstrap.sh`.

## Documentation

- [`docs/`](docs) — as-built foundation docs (architecture, system design, DB, API, deploy, decisions).
- [`docs/vision/`](docs/vision) — the full north-star product & architecture specification.
- [`docs/NEXT_STEPS.md`](docs/NEXT_STEPS.md) — where the AI orchestration phase plugs in.

## Status

Foundation phase · v0.1.0 · open-source (early). The production foundation is in place;
the AI orchestration layer is the active build. Contributions welcome — see the roadmap in
[`docs/NEXT_STEPS.md`](docs/NEXT_STEPS.md).
