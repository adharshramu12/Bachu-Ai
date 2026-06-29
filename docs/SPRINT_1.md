# Sprint 1 — Vertical Slice (Mission Run)

The first complete end-to-end experience: create an organization → create a
mission → run it → watch six roles collaborate, debate, and decide live →
approve → final report → memory saved.

## The flow (as built)

```
Org (exists) ─► Create Mission ─► Start
   │
   ▼  (orchestrator runs as an in-process async task; events → bus → WebSocket)
CEO plans ─► CTO · Finance · Marketing · Legal · Research analyze IN PARALLEL
   │             (each: Waiting → Thinking → Completed, streamed live)
   ▼
Debate (Finance opposes budget ⟷ Marketing pushes expansion ⟶ CEO resolves)
   ▼
CEO final decision ─► streamed executive report
   ▼
HUMAN APPROVAL  (Approve · Reject · Ask for revision[→ CEO revises once])
   ▼
Mission memory saved to Supabase ─► mission.completed
```

## AI runtime

- **Gemma 4 on Cerebras** is the primary model (OpenAI-compatible API,
  `response_format: json_object`). All role reasoning goes through it.
- **Structured JSON, validated:** every model reply is parsed and validated into
  a Pydantic schema before it is emitted (`app/services/ai/schemas.py`), with a
  one-shot repair on malformed JSON or validation failure.
- **Demo-safe fallback:** when `CEREBRAS_API_KEY` is unset, a deterministic
  `MockProvider` produces believable output so the full flow (incl. the debate)
  runs offline. The UI shows "Demo mode (no API key)" vs "Gemma 4 · Cerebras".

## Architecture additions (within the approved stack)

| Piece               | File                                                        | Note                                                                        |
| ------------------- | ----------------------------------------------------------- | --------------------------------------------------------------------------- |
| Event bus           | `app/services/bus.py`                                       | Redis pub/sub when `REDIS_URL` set; in-process fallback otherwise           |
| AI provider         | `app/services/ai/provider.py`                               | `CerebrasProvider` + `MockProvider` + `generate_validated`                  |
| Prompts             | `app/services/ai/prompts.py`                                | per-role prompts, JSON-keyed                                                |
| Orchestrator        | `app/services/orchestrator.py`                              | lifecycle engine; runs as a background asyncio task; emits events           |
| Checkpoints         | `app/services/checkpoints.py`                               | in-process human-approval gating                                            |
| Mission service/API | `app/services/mission_service.py`, `app/api/v1/missions.py` | create/list/get/start/approval/timeline                                     |
| Realtime            | `app/api/v1/ws.py`                                          | `WS /ws/missions/{id}` — replay persisted timeline, then live (seq-deduped) |
| Migration           | `alembic/versions/0002_mission_run.py`                      | mission result columns                                                      |

**Memory:** stored in `memories` (tier `semantic`, `mission_id` set) with the
mission, decision, and executive summary; durable result columns also live on
`missions`.

## API (new)

```
POST /api/v1/organizations/{orgId}/missions     create
GET  /api/v1/organizations/{orgId}/missions     list
GET  /api/v1/missions/{id}                       get
POST /api/v1/missions/{id}/start                 run (202; observe over WS)
POST /api/v1/missions/{id}/approval              { action: approve|reject|revise, note? }
GET  /api/v1/missions/{id}/timeline              replay events
WS   /ws/missions/{id}                            live stream
```

Event envelope: `{ type, missionId, seq, ts, payload }` (camelCase throughout).

## Run it

```bash
# 1) Infra
docker compose -f docker/docker-compose.yml up -d db redis
# 2) API (mock provider works with no key; set CEREBRAS_API_KEY for live Gemma)
cd apps/api && . .venv/Scripts/activate && alembic upgrade head && uvicorn app.main:app --reload --port 8000
# 3) Web
pnpm --filter @bachu/web dev
# Create org on /dashboard → open it → create a mission → Start → watch it run.
```

Set live AI: `CEREBRAS_API_KEY=...` (and optionally `REDIS_URL=redis://localhost:6379/0`) in `apps/api/.env`.

## Verified in this environment

- Backend: `ruff` clean, `mypy` clean (52 files), `pytest` 9/9 — including a
  **full-lifecycle orchestration test** (mock provider + fakes) asserting all six
  roles complete, the debate opens/resolves, decision + report + approval +
  memory + completion fire.
- Frontend: `typecheck`, `eslint`, `prettier`, and `next build` all pass.

## Not verified here (no Postgres / Redis / Cerebras in the build env)

A live run against Supabase + a real WebSocket in the browser, and live Gemma
calls. The pieces are wired and unit/contract-tested; validate on a machine with
the services. (See Tech debt.)

## Tech debt / known limits (Sprint 1)

- **Orchestration is in-process** (asyncio task). A process restart mid-mission
  loses the run; checkpoints are single-instance. Fine for the demo; a worker +
  durable queue is the Sprint 2 upgrade.
- **No auth/RLS yet** — missions are org-scoped at the schema level but not
  access-controlled.
- **WS replay/live race** is handled by seq-dedupe + reset-on-reconnect; not a
  formal resume cursor.
- **Cerebras tool-use/JSON reliability** is mitigated by validate+repair; live
  testing against Gemma is still needed to tune prompts.
- **Report deltas aren't persisted** (only `report.ready`), so a reconnect shows
  the final summary, not the re-typed stream.
