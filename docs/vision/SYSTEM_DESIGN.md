# BACHU — System Design

**Scope:** The internal mechanics — data flow, consistency model, projections, concurrency, failure handling, and capacity. Complements `ARCHITECTURE.md` (which covers the macro picture and tech choices).

---

## 1. Domain Model (Aggregates)

```
Organization (aggregate root)
├── DNA                 # values, risk tolerance, decision style, voting policy  (ORGANIZATION_DNA.md)
├── Department[]        # functional unit, owns a charter + roster
│   └── Role[]          # an agent persona: title, expertise, system prompt seed (AGENTS.md)
├── MemoryRefs          # pointers into Memory Engine (MEMORY_ENGINE.md)
└── KnowledgeGraphRef   # org-scoped subgraph (KNOWLEDGE_GRAPH.md)

Mission (aggregate)
├── Goal / constraints / success criteria
├── Plan                # DAG of Tasks mapped to departments
├── Task[]              # unit of execution, assigned to a Role
├── Deliberation[]      # debate + vote records
├── Checkpoint[]        # human gates
├── Blackboard          # shared artifacts/drafts for the mission
└── Outcome             # scored result → drives Evolution
```

**Invariant:** an Organization is identified by `org_id`; a Mission by `mission_id` and always belongs to exactly one org. All events carry both.

## 2. Consistency Model

BACHU is **event-sourced with CQRS**:

- **Write side:** Commands → the kernel validates against current state → appends one or more **events** to the event store (Postgres `events` table, append-only) → publishes to the Event Bus.
- **Read side:** **Projectors** consume events and maintain denormalized **read models** (e.g., `mission_view`, `org_roster`, `decision_log`) optimized for the UI and API.
- **Realtime side:** the WS gateway is just another consumer that forwards events to subscribed clients.

**Guarantees:**
- **Per-aggregate ordering & optimistic concurrency** via a monotonic `version` per `(aggregate_type, aggregate_id)`. Appends use `WHERE expected_version = current_version`; conflicts retry.
- **At-least-once** delivery on the bus → **all consumers are idempotent** (dedupe by `event_id`).
- **Read models are eventually consistent.** The UI is built to render "in-flight" states gracefully (optimistic + reconciled).

**Why event sourcing:** it is the *only* model where "watch the org operate in real time," "full audit of who decided what," and "replay a mission" all fall out of the same mechanism. **Trade-off:** read models add complexity and eventual consistency. **Mitigation:** a small, well-named set of projections; the event log doubles as the audit log so we don't build a second system.

## 3. End-to-End Mission Flow (the spine)

```
User                API GW            Kernel (BOK)             Event Bus         Projectors        WS GW          Memory/KG
 │  POST /missions    │                  │                        │                 │               │                │
 ├───────────────────►│  validate, RBAC  │                        │                 │               │                │
 │                    ├─emit MissionRequested──────────────────► (append+publish)   │               │                │
 │                    │                  │◄──consume──────────────┤                 │               │                │
 │                    │                  │ Conductor: classify+scope (Haiku)         │               │                │
 │                    │                  ├─emit MissionPlanned (DAG) ──────────────► │──project──►mission_view        │
 │                    │                  │                        │                 │──fanout──►client (org chart fills in)
 │                    │                  │ Staffing: assign roles  │                 │               │                │
 │                    │                  ├─emit TasksAssigned ───► │                 │               │                │
 │                    │                  │ Departments execute (parallel actors)     │               │  ◄─recall──────┤ Memory read
 │                    │                  ├─emit AgentMessage* (streaming tokens) ──► │──fanout──► live channels       │
 │                    │                  │ Disagreement → Deliberation              │               │                │
 │                    │                  ├─emit DebateOpened / Argument* / VoteCast / Decided ─────► │──► decision log │
 │                    │                  │ Checkpoint reached                       │               │                │
 │                    │                  ├─emit CheckpointRequested ──────────────► │──fanout──► approval modal      │
 │  POST /interventions (approve/redirect)│                        │                 │               │                │
 ├───────────────────►│─emit CheckpointResolved ─────────────────►│ resume          │               │                │
 │                    │                  │ Synthesis + Review (critic)              │               │                │
 │                    │                  ├─emit ArtifactProduced ─────────────────► │──► artifact panel              │
 │                    │                  ├─emit MissionCompleted (Outcome scored)──►│               │   ─persist────►│ episodic+KG write
 │                    │                  │ Reflection: update memory, tune DNA      │               │   ─reflect────►│ semantic/proc + DNA delta
 │◄── final artifact / stream ───────────┤                        │                 │               │                │
```

Lifecycle states and transition rules are specified in `ORCHESTRATOR.md` §Mission Lifecycle.

## 4. Component Internals

### 4.1 Conductor (mission router)
- Classifies the mission (domain, complexity, risk) with a cheap model (Haiku).
- Produces an initial **Plan**: a DAG of tasks mapped to departments, with dependencies and a deliberation/budget policy derived from Org DNA.
- Emits `MissionPlanned`. Re-plans on major checkpoint redirects.

### 4.2 Department actor
- Owns a charter and a roster of Role actors. Receives `TaskAssigned`, decomposes if needed, schedules Role turns, aggregates results, and surfaces cross-department dependencies as messages on the bus.
- Maintains a **department-local working set** on the blackboard.

### 4.3 Role actor (the leaf worker)
- Hydrates context: system-prompt seed (from Role + DNA) + relevant memory recall + blackboard slice + task spec.
- Executes a **turn**: may stream reasoning, call tools, write artifacts, or raise a `Disagreement`/`Proposal`.
- All outputs are structured (tool-call schema) so they're machine-routable, not just prose. (See `AGENTS.md`.)

### 4.4 Deliberation engine
- Triggered by conflicting proposals or a decision node in the plan.
- Runs the **Deliberation Protocol** (propose → critique → revise → vote) bounded by a turn/cost budget. Votes weighted per DNA voting policy; ties resolved per DNA (expertise weight / chair tiebreak / escalate to human). Full algorithm in `ORCHESTRATOR.md` §Deliberation.

### 4.5 Blackboard
- Mission-scoped shared store (Redis hash + Postgres durable snapshot). Holds drafts, artifacts, intermediate findings. Versioned; writes emit `BlackboardUpdated` events so the UI can show artifacts forming live.

### 4.6 Projectors
- Pure functions `(read_model_state, event) → read_model_state`. Run in a consumer group; checkpoint their stream position; rebuildable from scratch by replaying events (this is also our disaster-recovery and schema-migration story).

## 5. Concurrency & Scheduling

- **Actor isolation:** each actor processes its mailbox **serially**, so no intra-actor races. Parallelism comes from **many actors** running concurrently (departments and roles across the org).
- **Scheduler:** an async task pool (asyncio) in the kernel; at scale, a distributed queue with org-sharded workers so one org's load never starves another.
- **Backpressure:** per-mission concurrency caps and a global model-call rate limiter prevent runaway fan-out and cost spikes.
- **Determinism aid:** every model call records its inputs/outputs as events, so a mission can be **replayed** deterministically against recorded responses (golden runs for the demo and for testing).

## 6. Failure Handling

| Failure | Detection | Response |
|---|---|---|
| Model call error/timeout | Adapter timeout + retry policy | Exponential backoff, fallback to alternate tier/model, then `TaskFailed` event + department re-route |
| Tool/sandbox crash | Exit code / timeout | Capture stderr as artifact, mark tool result failed, agent decides retry/abandon |
| Projector lag/crash | Consumer lag metric | Restart from last checkpoint; idempotent replay |
| Bus outage (Redis) | Health check | Kernel buffers events to WAL (Postgres) and republishes on recovery |
| Poison event | Repeated handler failure | Dead-letter stream + alert; mission paused, not lost |
| Deliberation non-convergence | Budget exceeded | Force-resolve via DNA tiebreak or escalate to human checkpoint |
| Cost runaway | Budget meter per mission | Soft-pause at threshold → request human approval to continue |

**Principle:** because the event log is the truth, almost every failure is recoverable by **replay** from the last good state; nothing is silently dropped.

## 7. Capacity & Cost (back-of-envelope)

Assume a "typical" mission: 4 departments × ~6 role turns + 1 deliberation (≈8 turns) ≈ **~32 model turns**.

- **Tiering:** ~5% Opus (high-stakes deliberation/synthesis), ~70% Sonnet (role work), ~25% Haiku (routing/classification/critique triage).
- **Levers:** prompt caching of static role/DNA preambles, early-stop on consensus, deliberation budget caps, parallelization to cut wall-clock (not cost).
- **Targets:** MVP mission wall-clock **< 90s to first artifact**, **< 4 min full**; cost tracked per mission and surfaced in the UI (transparency doubles as a trust feature). Detailed model strategy in `AI_ENGINE.md`.

## 8. Scaling Path

1. **Vertical first:** one beefy node runs everything; Postgres + Redis managed.
2. **Split realtime:** extract WS gateway, add pub-sub backplane.
3. **Split kernel:** kernel workers behind the queue, sharded by `org_id`.
4. **Bus upgrade:** Redis Streams → NATS JetStream/Kafka, partitioned by `org_id`.
5. **DB scale:** read replicas for projections; partition `events` by `(org_id, month)`; move vectors to a dedicated store if pgvector saturates.
6. **Multi-region:** route by org home-region; event log is the replication unit.

## 9. Non-Functional Requirements

- **Availability:** 99.9% for command/read APIs; realtime degrades to SSE/polling, never hard-fails the mission.
- **Durability:** event store is the system of record; nightly logical backups + PITR.
- **Latency:** P50 first-token < 2s; P95 checkpoint round-trip < 1s (excluding human think time).
- **Auditability:** any decision reconstructable from events with full provenance.
- **Security:** tenant isolation by `org_id` on every query; sandboxed tools; least-privilege connectors (`SECURITY.md`).
