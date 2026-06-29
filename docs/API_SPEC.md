# API Spec — Foundation

Base URL: `http://localhost:8000` · Version prefix: `/api/v1` · Interactive docs: `/docs`.

All responses use the envelope:

```jsonc
// success
{ "ok": true, "data": <T> }
// error
{ "ok": false, "error": { "type": string, "title": string, "status": number,
                          "detail"?: string, "issues"?: [{ "field": string, "message": string }] } }
```

## Meta

### `GET /`

Service banner. → `{ ok, data: { service, version, docs, health } }`

## Health

### `GET /api/v1/health`

Liveness. → `data: { status:"ok", service, version, environment, uptimeSeconds }`

### `GET /api/v1/health/ready`

Readiness incl. dependency checks. → `data: { status:"ready"|"degraded", checks:[{ name, ok, detail? }] }`
(Always HTTP 200; the body reports degraded — DB errors are caught and surfaced as a check.)

### `GET /api/v1/health/db`

Explicit DB probe. → `data: { name:"database", ok: boolean, detail? }`

## Organizations

### `GET /api/v1/organizations`

List (excludes soft-deleted, newest first). → `data: Organization[]`

### `POST /api/v1/organizations`

Create. Body:

```json
{ "name": "Northstar", "slug": "northstar", "description": "optional" }
```

- `name` required (1–200). `slug` optional (≤80, derived from name if omitted).
- → `201 { ok, data: Organization }`
- Duplicate slug → `409` conflict envelope. Invalid body → `422` with `issues`.

### `GET /api/v1/organizations/{organization_id}`

Fetch by UUID. → `data: Organization` · not found → `404`.

### `Organization` shape (camelCase)

```ts
{
  (id, ownerId, name, slug, description, status, createdAt, updatedAt, deletedAt);
}
```

## WebSocket (SKELETON)

### `WS /ws`

Accepts a connection, sends `{ type:"system", event:"connected" }`, then **echoes**
received text as `{ type:"echo", data }`. No auth, rooms, or event orchestration —
that is the AI phase (Prompt 3).

## Conventions

- **Auth:** none enforced yet (foundation). Endpoints are structured so an auth
  dependency drops into `app/api/deps.py` without touching routes.
- **Tenancy:** all domain data is `organization_id`-scoped at the schema level.
- **Errors:** centralized handlers (`app/core/errors.py`) guarantee the envelope.
- **Validation:** Pydantic v2 on input; typed schemas on output.

## Not yet present (Prompt 3 will add)

Missions execution, departments behavior, events streaming, memory/knowledge
queries, AI generation endpoints. The route registry (`@bachu/shared/routes.ts`)
is the place to declare new paths so web and API stay in sync.
