# Roadmap — Foundation View

Product roadmap (full): [vision/ROADMAP.md](vision/ROADMAP.md). This is the
build-phase view.

## ✅ Phase 1 — Foundation (this phase, complete)

Monorepo, web shell, API service, Supabase schema + migrations, typed contract,
the web→API→DB vertical slice, Docker, CI, docs. **No AI, by design.**

## ▶ Phase 2 — AI Orchestration (Prompt 3, next)

The intelligence layer, built on the seams this phase left:

- Cerebras/Gemma provider implementing `AIProvider`; real `AIService`.
- `OrchestrationService`: mission lifecycle, departments, roles.
- Debate / voting / conflict resolution.
- Event streaming over the `/ws` endpoint (replace the echo skeleton).
- Memory capture + retrieval (then pgvector); knowledge-graph population.
- Prompt registry populated in `@bachu/prompts`.

See [NEXT_STEPS.md](NEXT_STEPS.md) for the exact plug-in points.

## Phase 3 — Product & Realtime UX

- React Flow "living org" view, live channels, debate panel (vision UI_UX).
- Realtime resume/replay; optimistic interventions.
- Auth + multi-tenancy + **RLS enforcement** (schema is already ready).

## Phase 4 — Enterprise & Scale

- SSO/SCIM, audit, data residency.
- Split the monolith along service boundaries (orchestration, realtime) as load
  demands; upgrade the `events` table into a true event-sourced spine + bus.

## Carry-forward items from the foundation

- Commit `pnpm-lock.yaml` (pin frontier deps).
- Validate Docker images on a Docker-enabled machine.
- Consider OpenAPI→TS codegen to auto-sync `@bachu/types` with the API.
