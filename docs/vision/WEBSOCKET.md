# BACHU — Realtime / WebSocket Layer

**How the org becomes watchable in real time.** The realtime gateway turns the server-side event stream into a live, bidirectional experience: events flow *out* to the client (the org operating live), and interventions flow *in* (human as a first-class actor). See `EVENT_BUS.md` (source of events) and `UI_UX.md` (what's rendered).

---

## 1. Goals

1. **Sub-second liveness** — the user sees agents "thinking," debating, and producing artifacts as it happens.
2. **Bidirectional** — interventions (approve/redirect/interject/veto) travel back over the same channel.
3. **Resumable** — reconnect without losing or duplicating events.
4. **Scalable fan-out** — many viewers per mission; many missions per org.
5. **Graceful degradation** — never hard-fail a mission because realtime hiccuped.

## 2. Transport Choice

| Option | Verdict |
|---|---|
| **WebSocket** | ✅ **Primary.** Bidirectional (needed for interventions), low overhead, broad support |
| **SSE** | ✅ **Fallback** for outbound-only when WS is blocked (corporate proxies); interventions then use REST POST |
| Long-poll | Last-resort fallback |

**Decision:** WebSocket primary, SSE+REST fallback. **Why not SSE-only:** interventions need a low-latency inbound path; doing that over separate REST calls works but WS keeps the model unified and snappier. **Why offer SSE at all:** enterprise networks sometimes block WS — degradation must be automatic.

## 3. Architecture

```
Client ──WS──► Realtime Gateway ──subscribe──► Event Bus ──► (per-mission streams)
   ▲                  │
   │ events out       │ interventions in ──► API/Kernel (as commands → events)
   └──────────────────┘
```

- The gateway is a **dedicated service** (separate from REST API) — long-lived connections scale differently than stateless requests.
- It subscribes to `org.{org_id}.mission.{mission_id}` streams and fans out to subscribed sockets ("rooms").
- Inbound intervention messages are **validated + authorized**, then handed to the kernel as commands (which become events). The gateway never mutates state directly — it's a translator.

## 4. Connection Lifecycle

```
1. CONNECT      wss://…/realtime?token=JWT
2. AUTH         JWT validated; user→org membership + RBAC resolved (SECURITY.md)
3. SUBSCRIBE    client sends {subscribe: mission_id|org_id}; gateway checks access, joins room
4. RESUME       client sends last_seq it saw; gateway replays missed events from the store
5. STREAM       events pushed as they arrive (coalesced deltas)
6. INTERVENE    client sends typed intervention frames; gateway → kernel
7. HEARTBEAT    ping/pong; idle timeout; auto-reconnect with backoff
8. CLOSE        clean unsubscribe; presence updated
```

## 5. Message Protocol (client ⇄ gateway)

**Server → client (envelope):**
```jsonc
{ "seq": 10432, "type": "DeliberationOpened", "mission_id": "…",
  "payload": { … }, "ts": "…" }
```
- `seq` is a per-mission monotonic cursor the client persists for resume.
- High-frequency `AgentMessageDelta` frames carry token chunks for live "typing."

**Client → server:**
```jsonc
{ "op": "subscribe",  "mission_id": "…", "last_seq": 10380 }
{ "op": "intervene",  "mission_id": "…", "kind": "approve|redirect|interject|veto",
  "payload": { … }, "client_msg_id": "uuid" }   // idempotency
{ "op": "ping" }
```

## 6. Resume & Exactly-Once-at-the-UI

- The client stores the last `seq` per mission. On reconnect it sends `last_seq`; the gateway **replays missed events from the durable log** (not from a volatile buffer), then resumes live.
- The client **dedupes by `seq`/`event_id`**, so at-least-once delivery becomes effectively exactly-once at the UI.
- **Why durable replay:** event store is the source of truth (`EVENT_BUS.md` §5), so a viewer can join late or reconnect and reconstruct the full mission timeline — including replaying a *completed* mission like a recording.

## 7. Fan-out & Scaling

| Scale | Approach |
|---|---|
| **MVP** | Single gateway node; in-process room registry; subscribes to Redis Streams |
| **Scale** | Multiple gateway nodes behind a sticky LB; a **pub-sub backplane** (Redis/NATS) so any node can serve any room; rooms keyed by `mission_id` |
| **Hot missions** | Many viewers on one mission → fan-out within the node; backpressure via per-socket send queues with drop-oldest for delta frames (never drop lifecycle events) |

- **Presence:** who's watching a mission (for collaborative viewing) tracked in Redis.
- **Delta vs. lifecycle priority:** if a slow client backs up, we may drop coalesced *delta* frames (the typing animation) but **never** lifecycle/decision/checkpoint events — correctness over animation.

## 8. Coalescing & Bandwidth

- Token deltas are coalesced server-side (flush every N tokens / M ms) before hitting the socket — prevents thousands of tiny frames.
- Large payloads (artifacts) are sent as references; the client fetches the blob via REST/object storage, keeping the socket light.

## 9. Security

- **Auth on connect** (JWT) + **authz on every subscribe** (org membership + role). A user can only subscribe to orgs/missions they may access.
- **Inbound validation:** intervention frames are schema-validated and re-authorized against the action class (e.g., only an Owner can `veto`).
- **Rate limiting** per connection; **origin checks**; WSS only (TLS). Details in `SECURITY.md`.

## 10. Failure Handling

| Failure | Behavior |
|---|---|
| Socket drops | Auto-reconnect (exp backoff) → resume via `last_seq`; mission keeps running server-side |
| Gateway node dies | LB routes to another node; client re-subscribes; backplane serves the room |
| Bus hiccup | Gateway reads from durable log to backfill; no client-visible loss |
| Client too slow | Drop coalesced deltas, preserve lifecycle events; optionally downshift to summary frames |
| Total realtime outage | Degrade to SSE, then to REST polling of read models — **mission completion never depends on realtime** |

**Principle:** realtime is an *observation layer*, not a *control dependency*. The mission runs on the kernel + event log regardless of who's watching.

## 11. Trade-offs

- **Dedicated gateway** adds a service. **Accepted** — connection lifecycle and scaling concerns are too different from REST to co-host past MVP.
- **At-least-once + client dedupe** instead of broker exactly-once. **Accepted** — simpler, and the durable-log replay makes resume trivial.
- **Dropping delta frames under backpressure** risks a stuttery animation for slow clients. **Accepted** — we guarantee correctness (all lifecycle/decision events) and treat smooth typing as best-effort.
