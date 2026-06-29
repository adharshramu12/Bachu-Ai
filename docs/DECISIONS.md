# Decisions — Foundation (ADRs)

Lightweight ADRs for the foundation phase. Product-level ADRs: [vision/DECISIONS.md](vision/DECISIONS.md).

---

### ADR-F1 — pnpm workspaces + Turborepo

**Decision:** Monorepo via pnpm workspaces, task running via Turborepo.
**Why:** Shared packages (`types`, `shared`, `ui`, `config`) link cleanly; cached,
parallel `build/lint/typecheck`. Standard for this stack.
**Alternatives:** npm/yarn workspaces (weaker DX), Nx (heavier than needed).
**Consequence:** Commit `pnpm-lock.yaml` to pin the frontier deps.

### ADR-F2 — Source-only shared TS packages (no build step)

**Decision:** `types`/`shared`/`ui`/`prompts` ship `.ts(x)` consumed via Next
`transpilePackages`; no per-package compile.
**Why:** Zero build orchestration, instant types across the repo, simplest path.
**Trade-off:** Consumers must transpile them (configured). Fine for an internal
monorepo; publishable packages would add a build later.

### ADR-F3 — Shared contract: `@bachu/types` + `@bachu/shared` routes

**Decision:** One source of truth for API shapes (TS types) and route paths;
the API mirrors them with camelCase Pydantic schemas.
**Why:** A breaking API change becomes a TypeScript error, not a runtime bug.
**Trade-off:** TS types and Pydantic schemas are kept in sync manually; a codegen
step (OpenAPI → TS) is a possible future improvement.

### ADR-F4 — FastAPI app-factory + layered architecture

**Decision:** `create_app()`; routers → services → repositories → models; cross
-cutting `core/` (config, logging, errors).
**Why:** Testable, low-coupling, and the obvious seam for the AI phase
(`OrchestrationService` peer to `OrganizationService`).
**Alternatives:** Fat routers (poor testability) — rejected.

### ADR-F5 — Event-sourced response envelope, centralized errors

**Decision:** All endpoints return `{ ok, data | error }`; handlers in
`core/errors.py` render every error the same way.
**Why:** Uniform client handling + typed `ApiClientError`; new endpoints inherit
it for free.
**Trade-off:** Health endpoints are enveloped too (not raw) — load balancers use
the HTTP status; the body carries detail.

### ADR-F6 — Supabase Postgres only; pgvector & RLS prepared, not used

**Decision:** Single Postgres for all data. `memories` ships **without** an
embedding column; no RLS policies yet.
**Why:** Matches the directive (one DB system); avoids speculative complexity.
The local `pgvector/pgvector` image makes the extension available when needed.
**Consequence:** Adding vectors/RLS is an additive migration + policy step later.

### ADR-F7 — Async SQLAlchemy 2.x + Alembic, handwritten initial migration

**Decision:** Typed `Mapped` models with reusable mixins; async Alembic env;
the initial migration is handwritten to match the metadata naming convention.
**Why:** Autogenerate couldn't run against a live DB at authoring time; matching
names means a later autogenerate diff is empty (no churn).
**Trade-off:** Manual care on the first migration; verified by byte-compilation
and review. Confirm against a live DB on first deploy.

### ADR-F8 — Tailwind v4 (CSS-first) + shadcn, dark-first

**Decision:** Tokens in `globals.css` via `@theme`; document defaults to `.dark`;
reduced-motion honored globally.
**Why:** v4's CSS-first config is simpler and faster; dark-first matches the
premium product aesthetic.
**Trade-off:** v4 + React 19 + Next 15 are recent; pinned via lockfile, guarded
by CI build.

### ADR-F9 — `cn` lives once in `@bachu/ui`

**Decision:** Single `cn` (clsx + tailwind-merge) in `@bachu/ui`; web's
`@/lib/utils` re-exports it (shadcn convention preserved).
**Why:** No duplicate utility; one place to change class-merging behavior.

### ADR-F10 — Cerebras/Gemma prepared via env + skeleton only

**Decision:** Env keys (`CEREBRAS_API_KEY`, `CEREBRAS_MODEL=gemma-4-31b`) and an
`AIProvider` protocol + `AIService` skeleton exist; **no** network calls.
**Why:** Lets Prompt 3 implement a provider against a stable interface without
touching the rest of the system. Keeps the foundation free of AI logic.
