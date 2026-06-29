# BACHU — Event Bus

**The spine of the system.** Everything in BACHU is an event; the bus is how events flow from the kernel to projectors, the realtime gateway, the memory engine, and observability. This is what makes the org "operate in real time" and fully auditable. See `SYSTEM_DESIGN.md` §2 for the consistency model.

---

## 1. Role of the Bus

```
Kernel (producers) ──► EVENT BUS ──► consumers:
                                      • Projectors (build read models)
                                      • Realtime Gateway (fan-out to clients)
                                      • Memory Engine (capture episodic / trigger reflection)
                                      • Knowledge Graph builder
                                      • Observability (metrics, tracing, audit sink)
```

The bus decouples producers from consumers: the kernel emits once; many subsystems react independently. Adding a consumer (e.g., a new analytics projector) requires **no change** to producers — this is also the seam along which we later extract microservices.

## 2. Event Model

Every event is an immutable, append-only fact:

```jsonc
{
  "event_id": "uuid",            // idempotency key
  "type": "DeliberationOpened",  // PascalCase domain event
  "org_id": "uuid",              // tenancy + partition key
  "mission_id": "uuid | null",
  "aggregate": { "type": "Mission", "id": "uuid", "version": 12 },  // optimistic concurrency
  "actor": { "type": "role|dept|conductor|human|system", "id": "…" },
  "payload": { /* type-specific */ },
  "causation_id": "event_id",    // the event that caused this one
  "correlation_id": "mission_id",// ties a whole mission's events together
  "ts": "iso8601",
  "schema_version": 1
}
```

- **`causation_id` + `correlation_id`** give a full causal trace — you can reconstruct exactly why anything happened (audit + debugging gold).
- **`aggregate.version`** enforces per-aggregate optimistic concurrency (no lost updates).

## 3. Core Event Catalog (illustrative)

| Domain | Events |
|---|---|
| Org | `OrganizationCreated`, `DepartmentSpawned`, `RoleHired`, `DnaInitialized`, `DnaDeltaApplied` |
| Mission | `MissionRequested`, `MissionScoped`, `MissionPlanned`, `TasksAssigned`, `MissionSynthesized`, `MissionReviewed`, `MissionDelivered`, `MissionEvolved`, `MissionClosed`, `MissionFailed`, `MissionCancelled` |
| Execution | `AgentTurnStarted`, `AgentMessageDelta`, `AgentMessageCompleted`, `ArtifactProduced`, `BlackboardUpdated` |
| Tools | `ToolCallRequested`, `ToolCallCompleted`, `ToolCallFailed` |
| Deliberation | `DeliberationOpened`, `ArgumentSubmitted`, `CritiqueSubmitted`, `VoteCast`, `DecisionMade` |
| Human | `CheckpointRequested`, `CheckpointResolved`, `HumanInterjected`, `HumanVetoed` |
| Memory/KG | `MemoryWritten`, `KnowledgeNodeAdded`, `KnowledgeEdgeAdded` |
| System | `BudgetThresholdReached`, `MissionPaused`, `ErrorRaised` |

Events are versioned (`schema_version`); upcasters handle old events on replay so we can evolve schemas without breaking history.

## 4. Topology

Events are organized by topic/stream, partitioned by `org_id` (ordering guarantee per org, parallelism across orgs):

```
org.{org_id}.lifecycle      — org/dna/department/role events
org.{org_id}.mission.{mid}  — all events for a mission (fine-grained for WS subscription)
org.{org_id}.system         — budgets, errors, ops
```

- **Per-mission streams** let the realtime gateway subscribe a client to exactly one mission cheaply.
- **`org_id` partitioning** preserves per-org ordering and isolates tenants for scaling and noisy-neighbor control.

## 5. Delivery Semantics

- **At-least-once** delivery. **All consumers are idempotent** (dedupe by `event_id`; projectors use upserts keyed by event/aggregate version).
- **Ordering:** guaranteed **per aggregate** (via `aggregate.version`) and per `org_id` partition; **not** globally — and we never require global ordering.
- **Durability:** the **event store (Postgres) is the source of truth**; the bus is a transport. If the bus loses a message, it can be **re-published from the store** (the store's `seq` is the high-water mark). This is the key reliability property: the bus can be ephemeral because the log is durable.

## 6. The Outbox Pattern (no dual-write bug)

Producers must atomically (a) append the event to the store and (b) publish to the bus. We avoid the dual-write race with a **transactional outbox**:

```
1. In one DB transaction: append event to `events` table (the durable log).
2. A relay process tails new rows (CDC/poll) and publishes to the bus.
3. Relay marks rows published; on crash, it resumes from the last published seq.
```

**Why:** guarantees the durable log and the bus never diverge — every published event is persisted first; every persisted event is eventually published. This is the backbone of "nothing is silently dropped."

## 7. Technology Choice

| Stage | Tech | Why |
|---|---|---|
| **MVP** | **Redis Streams** (consumer groups) | Already running Redis; consumer groups give at-least-once + replay; zero new infra; perfect for hackathon→early product |
| **Scale** | **NATS JetStream** or **Kafka** | Higher throughput, partitions by `org_id`, longer retention, stronger ops story |

The producer/consumer code targets a `Bus` interface, so the swap is a config change:

```python
class Bus(Protocol):
    async def publish(self, topic: str, event: Event) -> None: ...
    async def subscribe(self, topics: list[str], group: str) -> AsyncIterator[Event]: ...
    async def ack(self, event_id: str) -> None: ...
```

**Decision (ADR-005):** Redis Streams for MVP. **Trade-off:** lower throughput ceiling and weaker multi-region story than Kafka. **Why acceptable:** the durable log is Postgres, not Redis; the bus is replaceable; and Redis Streams comfortably handles early load with the simplest ops.

## 8. Replay & Recovery

- **Rebuild any read model** by replaying events from the store (projectors are pure functions).
- **Replay a mission** deterministically for debugging/demo (model calls recorded as events).
- **Disaster recovery:** restore Postgres → re-publish from the log → all read models and the realtime view reconstruct.
- **Schema migration:** add a new projector, replay history into it, swap reads — zero-downtime read-model evolution.

## 9. Backpressure & Flow Control

- **Delta coalescing:** `AgentMessageDelta` events are flushed every N tokens / M ms to avoid event storms during streaming.
- **Consumer lag metrics** per group; autoscale or alert on lag.
- **Per-org rate caps** prevent one org's mission from starving the bus.

## 10. Observability of the Bus Itself

- Every event flows to an **audit sink** (immutable) — this *is* the compliance log.
- Metrics: publish rate, consumer lag, dead-letter count, replay duration.
- **Dead-letter stream** for poison events (handler fails repeatedly) → alert + quarantine; the mission pauses rather than crashing.

## 11. Trade-offs Summary

- **Event-sourced bus** adds eventual consistency on read models. **Accepted** — it's the only design that gives real-time legibility + audit + replay from one mechanism.
- **At-least-once** forces idempotency everywhere. **Accepted** — simpler and safer than exactly-once theater; idempotency keys are cheap.
- **Redis MVP** caps throughput. **Accepted** — durable log is elsewhere; clean upgrade path.
