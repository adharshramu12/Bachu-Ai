# BACHU — Documentation

Two layers of docs:

- **`docs/` (this level) — as-built foundation docs.** What this repository
  actually contains today (the foundation phase) and how to run it.
- **[`docs/vision/`](vision) — the north-star specification.** The full product
  and architecture spec for where BACHU is going (multi-agent orchestration,
  memory, knowledge graph, event sourcing, etc.). The foundation is built so the
  vision can be implemented on top of it without refactoring.

## Foundation docs

| Doc                                  | What it covers                                                               |
| ------------------------------------ | ---------------------------------------------------------------------------- |
| [PRD.md](PRD.md)                     | Problem, scope of _this_ phase, what's intentionally deferred                |
| [ARCHITECTURE.md](ARCHITECTURE.md)   | Monorepo layout, stack, how the pieces fit                                   |
| [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md) | Request flow, the vertical slice, contracts, extension seams                 |
| [DATABASE.md](DATABASE.md)           | Schema, tables, conventions, migrations, pgvector/RLS readiness              |
| [API_SPEC.md](API_SPEC.md)           | Endpoints, envelopes, errors, the WebSocket skeleton                         |
| [DEV_SETUP.md](DEV_SETUP.md)         | Run it locally (with or without Docker)                                      |
| [DEPLOYMENT.md](DEPLOYMENT.md)       | Docker, CI, environments, deploy targets                                     |
| [DECISIONS.md](DECISIONS.md)         | Foundation ADRs (and why)                                                    |
| [ROADMAP.md](ROADMAP.md)             | Phase plan from foundation to product                                        |
| [NEXT_STEPS.md](NEXT_STEPS.md)       | Exactly what Prompt 3 (AI orchestration) should build, and where it plugs in |

## TL;DR

```bash
pnpm install
# Postgres: docker compose -f docker/docker-compose.yml up db   (or use Supabase)
cp apps/api/.env.example apps/api/.env && cp apps/web/.env.example apps/web/.env.local
pnpm api:migrate
pnpm api:dev                         # API → http://localhost:8000/docs
pnpm --filter @bachu/web dev         # Web → http://localhost:3000
```
