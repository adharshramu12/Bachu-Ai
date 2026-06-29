# Architecture — Foundation

How the foundation is organized and why. For the target (future) architecture see
[vision/ARCHITECTURE.md](vision/ARCHITECTURE.md).

## Monorepo layout

```
bachu/
├── apps/
│   ├── web/                  Next.js 15 + React 19 (UI shell)
│   └── api/                  FastAPI (Python 3.11) service
├── packages/
│   ├── config/               shared TypeScript base config (tsconfig)
│   ├── types/                shared domain + API contract types (TS)
│   ├── shared/               framework-agnostic constants + API route registry
│   ├── ui/                   shared design-system primitives (cn, Logo)
│   └── prompts/              prompt registry — PLACEHOLDER for Prompt 3
├── docker/                   Dockerfiles + docker-compose (local dev)
├── .github/workflows/        CI (web + api)
├── scripts/                  bootstrap / check helpers
└── docs/                     foundation docs (+ docs/vision north-star spec)
```

**Why pnpm + Turborepo:** workspace linking for shared packages + cached,
parallel task running (`turbo run build/lint/typecheck`). It's the standard
production setup for this stack and keeps web/api/packages in one coherent repo.

## Stack

| Layer            | Choice                                       | Notes                                       |
| ---------------- | -------------------------------------------- | ------------------------------------------- |
| Web              | Next.js 15, React 19, TypeScript             | App Router, RSC + client islands            |
| Styling          | Tailwind CSS v4, shadcn/ui                   | CSS-first config, dark-first tokens (oklch) |
| Client state     | Zustand (UI) + TanStack Query (server state) | clear split: UI vs. server data             |
| Forms/validation | React Hook Form + Zod                        | used in the create-organization slice       |
| Motion / icons   | Framer Motion, Lucide                        | subtle, meaning-bearing motion              |
| API              | FastAPI, Uvicorn                             | async, app-factory pattern                  |
| Validation       | Pydantic v2                                  | camelCase wire contract                     |
| ORM              | SQLAlchemy 2.x (async)                       | typed `Mapped` models + mixins              |
| Migrations       | Alembic (async env)                          | handwritten initial migration               |
| DB               | **Supabase Postgres only**                   | pgvector/RLS-ready, not yet used            |
| Logging          | structlog                                    | console (local) / JSON (prod)               |

## How the pieces fit

```
┌── apps/web ─────────────────────────────┐        ┌── apps/api ───────────────────────────┐
│ App Router shell                        │  HTTP  │ FastAPI app factory (main.py)         │
│  components/ (ui, shell, dashboard)     │ ─────► │  api/v1: health, organizations        │
│  hooks/ (TanStack Query)                │  REST  │  /ws  (skeleton)                      │
│  lib/api-client.ts ── uses ──►          │        │  services/ (org real, ai skeleton)    │
│  @bachu/shared (routes)                 │        │  repositories/ ──► models/ (SQLAlchemy)│
│  @bachu/types  (contract) ◄─ same types─┼────────┤  schemas/ (Pydantic, camelCase)       │
└─────────────────────────────────────────┘        └──────────────┬────────────────────────┘
                                                                   │ async SQLAlchemy
                                                          ┌────────▼─────────┐
                                                          │ Supabase Postgres │
                                                          └───────────────────┘
```

**The contract is shared, not duplicated.** Route paths live in `@bachu/shared`;
request/response shapes live in `@bachu/types`. The API's Pydantic schemas
serialize camelCase to match those TS types, and the web client imports them — so
a breaking change surfaces as a TypeScript error, not a runtime surprise.

## Layering (backend)

```
api (routers)  →  services (business logic)  →  repositories (data access)  →  models (ORM)
        deps.py wires sessions/services;  schemas/ define the wire contract
        core/ holds config, logging, errors (cross-cutting)
```

Each layer depends only on the one below it. The router is thin; rules live in
services; SQL lives in repositories. This is the seam the AI phase extends (e.g.
an `OrchestrationService` alongside `OrganizationService`).

## Extension seams for Prompt 3 (designed-in, unbuilt)

- `apps/api/app/services/ai_service.py` — `AIProvider` protocol + `AIService`
  skeleton (no network). Cerebras/Gemma provider implements the protocol.
- `apps/api/app/api/v1/ws.py` — WebSocket endpoint (echo) → becomes the realtime
  event stream.
- `apps/api/app/models/event.py`, `memory.py`, `knowledge.py` — tables exist;
  intelligence/retrieval does not.
- `packages/prompts` — empty typed registry for prompt templates.

## What we deliberately did **not** do

- No microservices (modular monolith; split later along service boundaries).
- No event bus / event sourcing yet (the `events` table is a placeholder shape).
- No vector store, no graph algorithms, no agent runtime.
- No second database — **Supabase Postgres is the only data system**.
