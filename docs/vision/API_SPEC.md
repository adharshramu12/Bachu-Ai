# BACHU — API Specification

**Scope:** The external contract — REST command/query API, the WebSocket realtime API, conventions, and core schemas. Realtime transport details in `WEBSOCKET.md`; auth in `SECURITY.md`.

---

## 1. Conventions

- **Base:** `https://api.bachu.app/v1` · **Realtime:** `wss://api.bachu.app/v1/realtime`
- **Auth:** `Authorization: Bearer <JWT>` on every request. JWT carries `user_id` + org memberships/roles.
- **Tenancy:** every resource is org-scoped; the API rejects cross-org access (403) by construction.
- **Content:** `application/json`. Times are ISO-8601 UTC. IDs are UUIDv4.
- **Idempotency:** mutating POSTs accept `Idempotency-Key` header (required for mission start + interventions).
- **Errors:** RFC-7807 problem+json:
  ```json
  { "type":"https://bachu.app/errors/budget-exceeded", "title":"Budget exceeded",
    "status":409, "detail":"Mission paused at $4.20 of $4.00 cap", "instance":"/v1/missions/…" }
  ```
- **Pagination:** cursor-based — `?limit=50&cursor=…` → `{ "data":[…], "next_cursor":"…" }`.
- **CQRS shape:** commands return `202 Accepted` + a resource you then **observe over WS** (work is async). Queries read projections.

## 2. Resource Overview

```
/orgs                      organizations (found, list, get, fork, delete)
/orgs/{id}/dna             organization DNA (get, propose delta, apply, rollback, history)
/orgs/{id}/departments     departments (CRUD)
/orgs/{id}/roles           roles (CRUD)
/orgs/{id}/missions        missions (start, list, get, cancel)
/missions/{id}/interventions   human gates/interjections/veto
/missions/{id}/timeline    event timeline (replay a mission)
/missions/{id}/artifacts   produced deliverables
/orgs/{id}/memory          memory browse/search
/orgs/{id}/knowledge       knowledge graph query
/templates                 DNA/org templates (list, get)
```

## 3. Organizations

**Found an org**
```http
POST /v1/orgs
{ "name":"Northstar", "template":"lean-startup@1.0",
  "departments":["research","engineering","growth"] }   // optional; else template defaults
→ 201 { "org_id":"…", "dna_version":1, "departments":[…] }
```

**Fork an org** (heredity — `ORGANIZATION_DNA.md` §8)
```http
POST /v1/orgs/{id}/fork
{ "name":"Northstar EU", "inherit_memory": true }
→ 201 { "org_id":"…", "forked_from":"…" }
```

**List / Get / Delete**
```http
GET    /v1/orgs?limit=50&cursor=…
GET    /v1/orgs/{id}
DELETE /v1/orgs/{id}          // soft-delete + scheduled purge; records DataPurged
```

## 4. Organization DNA

```http
GET   /v1/orgs/{id}/dna                       → current DNA (traits, values, policies, version)
GET   /v1/orgs/{id}/dna/history               → version log w/ rationale + driving outcomes
POST  /v1/orgs/{id}/dna/deltas                // propose a change (also produced by evolution)
      { "traits": { "rigor": 0.7 }, "rationale":"review bounced 3x last mission" }
      → 202 { "delta_id":"…", "status":"pending_approval|applied" }   // governance traits need approval
POST  /v1/orgs/{id}/dna/deltas/{delta_id}/approve   → 200 (applies; bumps version)
POST  /v1/orgs/{id}/dna/rollback              { "to_version": 5 } → 200
```

## 5. Departments & Roles

```http
POST   /v1/orgs/{id}/departments   { "name":"Legal", "charter":"…", "spawn_policy":"on_demand" }
GET    /v1/orgs/{id}/departments
POST   /v1/orgs/{id}/roles         { "department_id":"…", "title":"Staff Engineer",
                                     "archetype":"ic", "expertise":["api-design"],
                                     "model_tier":"worker", "tools":["web.search","code.exec"] }
PATCH  /v1/orgs/{id}/roles/{role_id}
DELETE /v1/orgs/{id}/roles/{role_id}
```

## 6. Missions (the core action)

**Start a mission**
```http
POST /v1/orgs/{id}/missions
Idempotency-Key: <uuid>
{ "goal":"Produce a go-to-market plan for our API product",
  "constraints":["budget under $5","B2B developers"],
  "success_criteria":["channel plan","positioning","30-day calendar"],
  "budget_usd": 5.00,
  "checkpoints":"dna_default" }            // or explicit gate list
→ 202 { "mission_id":"…", "realtime":"wss://…/realtime?subscribe=<mission_id>" }
```
> The response is intentionally thin — the client **subscribes over WS** and watches the org work. (See `WEBSOCKET.md`.)

**Observe / control**
```http
GET    /v1/missions/{id}                 → mission_view projection (state, plan, depts, cost)
GET    /v1/missions/{id}/timeline?cursor=…   → ordered events (replay / late-join)
GET    /v1/missions/{id}/decisions       → decision_log (debates, tallies, dissent)
GET    /v1/missions/{id}/artifacts       → produced deliverables (+ blob URLs)
POST   /v1/missions/{id}/cancel          → 202
```

## 7. Human Interventions

```http
POST /v1/missions/{id}/interventions
Idempotency-Key: <uuid>
{ "kind":"approve|reject|redirect|interject|veto",
  "target":"checkpoint:<id>|task:<id>|decision:<id>|mission",
  "payload": { "note":"tighten the budget section", "constraints":["under $3"] } }
→ 202   // becomes a CheckpointResolved / HumanInterjected / HumanVetoed event; kernel resumes
```
- `approve`/`reject` resolve a gate; `redirect` re-plans from current state; `interject` injects a message into a department channel; `veto` hard-stops a target. Authorization is enforced per action class (e.g., only Owner/Admin may `veto`). See `SECURITY.md`.

## 8. Memory & Knowledge APIs

```http
GET  /v1/orgs/{id}/memory?tier=semantic&q=pricing&limit=20   → ranked memories w/ provenance
GET  /v1/orgs/{id}/memory/{memory_id}                        → full record + sources + lineage
POST /v1/orgs/{id}/knowledge/query
     { "seed":"Postgres decision", "expand_depth":2, "edge_types":["BASED_ON","SUPPORTS"] }
     → { "nodes":[…], "edges":[…] }                          // subgraph for the Knowledge Map
DELETE /v1/orgs/{id}/memory/{memory_id}                      → archive (audited)
```

## 9. Templates

```http
GET /v1/templates?kind=dna|org      → list (lean-startup, enterprise-rigor, research-lab, …)
GET /v1/templates/{id}              → full template definition
```

## 10. WebSocket API (summary; full spec in `WEBSOCKET.md`)

```
Connect:   wss://api.bachu.app/v1/realtime?token=<JWT>
→ {op:"subscribe", mission_id, last_seq}         // late-join/resume via durable replay
← {seq, type, mission_id, payload, ts}           // events out (incl. AgentMessageDelta token chunks)
→ {op:"intervene", mission_id, kind, payload, client_msg_id}   // interventions in (idempotent)
→ {op:"ping"} / ← {op:"pong"}
```

## 11. Rate Limits & Quotas

- Per-user and per-org token-bucket limits (returned via `X-RateLimit-*` headers; `429` + `Retry-After` on exceed).
- Per-org **mission budget** enforced server-side (`budget_usd`); exceeding triggers `MissionPaused` + a checkpoint, surfaced as `409` on attempts to force-continue without approval.

## 12. Versioning & Compatibility

- **URL-versioned** (`/v1`). Additive changes are non-breaking; breaking changes → `/v2` with overlap + deprecation window.
- **Event schema versions** are independent of the HTTP API version (`schema_version` per event; upcasters on replay).
- **Webhooks (V1+):** orgs can register `mission.completed`, `checkpoint.requested`, etc. for server-to-server integration (signed payloads).

## 13. Design Rationale

- **CQRS over REST:** commands are async (`202` + observe over WS) because a mission isn't a request/response — it's a process you watch. Forcing it into synchronous REST would lie about the system's nature.
- **Idempotency keys** on mission start/intervention: prevents duplicate missions/votes on retries — critical when a flaky network meets a costly model run.
- **Thin command responses + rich WS stream:** keeps the HTTP layer simple and pushes liveness to the channel built for it.
- **Provenance in read APIs** (memory/knowledge/decisions): the API exposes *why*, not just *what* — the legibility pillar reaches all the way to the contract.
