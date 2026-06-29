# Next Steps — What Prompt 3 (AI Orchestration) Should Build

This phase deliberately stopped at the foundation. Here is exactly where the AI
orchestration system attaches, so it can be added **without refactoring**.

## The seams (already in the repo)

| Seam          | File                                  | What to do                                                                                                                                |
| ------------- | ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| AI provider   | `apps/api/app/services/ai_service.py` | Implement `AIProvider` (e.g. `CerebrasGemmaProvider.complete/stream`) using `CEREBRAS_API_KEY` / `CEREBRAS_MODEL`. Make `AIService` real. |
| Orchestration | `apps/api/app/services/` (new)        | Add `OrchestrationService` (peer of `OrganizationService`) for the mission lifecycle.                                                     |
| Realtime      | `apps/api/app/api/v1/ws.py`           | Replace echo with room-based event streaming; add connect auth + resume.                                                                  |
| Events        | `apps/api/app/models/event.py`        | Promote to an event-sourced log (versioning, projections, a bus). See [vision/EVENT_BUS.md](vision/EVENT_BUS.md).                         |
| Memory        | `apps/api/app/models/memory.py`       | Add the pgvector `embedding` column (new migration) + retrieval.                                                                          |
| Knowledge     | `apps/api/app/models/knowledge.py`    | Populate nodes/edges from events; add traversal/queries.                                                                                  |
| Prompts       | `packages/prompts/src/index.ts`       | Populate the typed `promptRegistry`; add `render()`.                                                                                      |
| Routes        | `packages/shared/src/routes.ts`       | Declare new endpoints here so web + API stay in sync.                                                                                     |
| Types         | `packages/types/src/`                 | Add the new contract shapes; the web client imports them.                                                                                 |

## Suggested build order

1. **Provider:** implement `AIProvider` for Cerebras/Gemma; unit-test `complete()`.
2. **Domain endpoints:** missions + departments CRUD (mirror the organizations
   slice: schema → repository → service → router → route registry → types).
3. **Orchestration loop:** `OrchestrationService` runs a mission → emits `events`.
4. **Realtime:** stream those events over `/ws`; wire the web mission shell to it.
5. **Memory:** capture episodic memory from events; add pgvector + retrieval.
6. **Knowledge graph:** build nodes/edges from events; expose a query endpoint.
7. **Frontend:** React Flow org view, live channels, debate panel (vision UI/UX).

## Guardrails to preserve

- Keep the **response envelope** and **typed contract** (`@bachu/types` /
  `@bachu/shared`) — every new endpoint inherits error handling + type safety.
- Keep the **layered backend** (router → service → repository → model); put logic
  in services, not routers.
- Keep **`organization_id` scoping** on every new table/query (RLS comes next).
- Add a migration for every schema change; preserve the naming convention so
  `alembic revision --autogenerate` stays clean.
- Update the relevant docs + an ADR for any significant decision.

## Definition of done for Prompt 3 (suggested)

A user creates an org, gives it a mission, and watches departments/roles execute
with at least one visible debate + decision, streamed live over WebSocket, with
the mission's events persisted and a basic memory recall on a second mission —
all on top of this foundation, no foundation rewrites.
