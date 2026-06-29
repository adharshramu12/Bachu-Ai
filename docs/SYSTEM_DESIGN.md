# System Design — Foundation

Concrete mechanics of the foundation: the vertical slice, the contract, error
handling, and the seams left for later. Target-state design lives in
[vision/SYSTEM_DESIGN.md](vision/SYSTEM_DESIGN.md).

## The vertical slice (what proves the foundation works)

Two flows exercise web → API → Postgres end-to-end:

**1. System status (read path, resilient to outages)**

```
Dashboard ─► useReadiness() ─► apiClient.getReadiness()
          ─► GET /api/v1/health/ready ─► _check_database(SELECT 1) ─► Postgres
          ◄─ { ok, data: { status, checks:[{database, ok}] } }
SystemStatus panel renders Web ✓ / API ✓ / DB ✓ (or degraded, gracefully)
```

The DB check catches connection errors and reports them as a _check result_, so
the UI shows "degraded" instead of crashing when Postgres is down.

**2. Create + list organizations (write + read path)**

```
CreateOrganizationForm (RHF + Zod)
  ─► useCreateOrganization() ─► POST /api/v1/organizations { name, slug? }
        API: validate (Pydantic) → OrganizationService.create()
             → slugify + uniqueness check → insert Organization (+ settings)
             → commit → return OrganizationOut (camelCase)
  ◄─ 201 { ok, data: Organization }
  ─► invalidate ["organizations"] ─► list refetches ─► appears in panel
```

## The shared contract

```
@bachu/shared/routes.ts     apiRoutes.organizations = "/api/v1/organizations"
@bachu/types/api.ts         ApiResponse<T> = { ok:true, data:T } | { ok:false, error }
@bachu/types/domain.ts      Organization { id, name, slug, status, createdAt, ... }
        ▲                                         ▲
        │ imported by                             │ produced by (camelCase)
apps/web/lib/api-client.ts                 apps/api/app/schemas/organization.py
```

- **Envelope:** every endpoint returns `{ ok, data }` on success or
  `{ ok, error:{ type, title, status, detail, issues? } }` on failure. The web
  client unwraps `data` and throws a typed `ApiClientError` otherwise.
- **camelCase everywhere on the wire:** Pydantic `CamelModel` (alias generator)
  serializes snake_case Python ↔ camelCase JSON ↔ TS types.

## Error handling

`apps/api/app/core/errors.py` registers handlers that all render the same
envelope:

| Source                                                   | → Status        | Notes                                          |
| -------------------------------------------------------- | --------------- | ---------------------------------------------- |
| `NotFoundError` / `ConflictError` / `ValidationAppError` | 404 / 409 / 422 | typed `AppError` subclasses raised by services |
| `RequestValidationError` (FastAPI)                       | 422             | maps to `error.issues[]` (field + message)     |
| `StarletteHTTPException`                                 | passthrough     | standard HTTP errors                           |
| unhandled `Exception`                                    | 500             | logged with stack; generic detail to client    |

## Concurrency & sessions

- One async SQLAlchemy session **per request** (`get_session` dependency); the
  engine is created lazily so import never opens a connection (tests, Alembic).
- Services own the unit of work (explicit `commit()` on writes); the dependency
  guarantees rollback + cleanup on error.

## Realtime (skeleton only)

`/ws` accepts a connection, sends a `system: connected` frame, and echoes
messages. No rooms, no auth, no event orchestration — that is Prompt 3. The web
mission shell shows a clearly-labeled placeholder for the future live stream.

## Health model

- `GET /api/v1/health` — liveness (process up, version, uptime).
- `GET /api/v1/health/ready` — readiness (runs dependency checks; DB today).
- `GET /api/v1/health/db` — explicit DB probe.
- Web `GET /health` (route handler) — web liveness + upstream-API reachability.

## Why it's shaped for the AI phase

- The **service layer** is where orchestration will live (an
  `OrchestrationService` peer to `OrganizationService`), depending on the same
  repositories.
- The **event/memory/knowledge tables** already exist, so capture can begin
  without migrations-as-archaeology.
- The **WebSocket endpoint** and **AIProvider protocol** are the two seams the AI
  runtime attaches to.
- The **envelope + typed client** mean new endpoints inherit error handling and
  type-safety for free.
