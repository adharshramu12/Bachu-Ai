# BACHU Orchestration Kernel (BOK)

**This is the heart of BACHU.** A custom orchestration engine purpose-built for persistent, governed, evolving organizations. Companion docs: `AI_ENGINE.md` (model strategy), `AGENTS.md` (role internals), `ORGANIZATION_DNA.md` (governance), `EVENT_BUS.md` (transport).

---

## 1. Design Goals

1. **Organization-native, not task-native.** The scheduler reasons about departments, roles, charters, and DNA — not just a graph of functions.
2. **Deliberation is a primitive**, not a pattern you assemble by hand.
3. **Event-sourced and replayable.** Every transition is an event; missions can be replayed deterministically.
4. **Governable.** Human checkpoints, veto, and intervention are built into the scheduler.
5. **Bounded.** Hard budgets on turns, cost, and wall-clock; no infinite agent loops.
6. **Model-agnostic.** The kernel speaks to a provider adapter, never a vendor SDK.

## 2. Why Not CrewAI / AutoGen / LangGraph

| Framework | Core abstraction | Why it can't be BACHU's kernel |
|---|---|---|
| **CrewAI** | Roles + sequential/hierarchical tasks | No persistence across runs, no DNA/governance, no event sourcing, no real-time legible substrate, no institutional memory model. Debate/voting are not first-class. |
| **AutoGen** | Conversable agents exchanging messages | Research framework; conversation-as-control-flow is hard to govern, budget, and audit; no org persistence/memory/evolution. |
| **LangGraph** | Stateful graph of nodes/edges | Excellent low-level plumbing, but it is *developer-assembled control flow*, not an organization. We would end up reimplementing departments, DNA, deliberation, memory, and event sourcing **on top** of it — at which point it's our kernel wearing a borrowed coat, with a leaky abstraction and an external dependency on our hottest path. |

**Decision (ADR-002):** build the kernel. We *do* borrow proven ideas (graph DAGs from LangGraph, conversable turns from AutoGen, role framing from CrewAI) but the substrate — actors + blackboard + event sourcing + DNA-governed deliberation — is ours and is the moat. **Trade-off:** more to build and maintain. **Why acceptable:** the differentiators are precisely the things these frameworks don't model; building on them would cap our ceiling at their abstractions.

## 3. Execution Model: Actors + Blackboard + Event Sourcing

- **Actors** — `Conductor`, `Department`, `Role`, `DeliberationChair`, `Critic`, `HumanLiaison`. Each owns a mailbox and processes messages serially (no intra-actor races). Concurrency = many actors at once.
- **Blackboard** — shared mission workspace (drafts, artifacts, findings). Actors read/write slices; writes emit events so the UI sees work forming live.
- **Event log** — the source of truth. Actors don't mutate shared state directly; they **emit events**, which update state and the blackboard via handlers/projectors.

This triad is deliberate: actors give clean concurrency + governance boundaries; the blackboard gives shared situational awareness (how real teams coordinate); event sourcing gives audit, replay, and real-time streaming for free.

## 4. Mission Lifecycle (state machine)

```
        ┌─────────┐
        │ CREATED │  mission requested, validated
        └────┬────┘
             ▼
        ┌─────────┐
        │ SCOPING │  Conductor classifies (domain/complexity/risk), sets budgets+policy from DNA
        └────┬────┘
             ▼
        ┌──────────┐
        │ PLANNING │  decompose → Task DAG mapped to departments
        └────┬─────┘
             ▼
        ┌──────────┐
        │ STAFFING │  departments assign roles; hydrate memory recall
        └────┬─────┘
             ▼
        ┌──────────┐        ┌──────────────┐
        │ EXECUTING│◄──────►│ DELIBERATING │  (entered on conflict/decision node; returns with a Decision)
        └────┬─────┘        └──────────────┘
             │  (checkpoint reached)
             ▼
        ┌──────────────┐
        │ AWAITING_HUMAN│  paused at a gate; resumes on intervention (approve/redirect/veto)
        └────┬─────────┘
             ▼
        ┌───────────┐
        │ SYNTHESIS │  consolidate department outputs into deliverable
        └────┬──────┘
             ▼
        ┌────────┐
        │ REVIEW │  Critic validates against success criteria; may bounce to EXECUTING
        └────┬───┘
             ▼
        ┌──────────┐
        │ DELIVERED│  artifact emitted to user
        └────┬─────┘
             ▼
        ┌──────────┐
        │ EVOLVING │  Reflection: write episodic memory, distill semantic/procedural, tune DNA
        └────┬─────┘
             ▼
        ┌────────┐
        │ CLOSED │
        └────────┘

   Terminal off-ramps from most states: FAILED (unrecoverable), CANCELLED (user), PAUSED (budget/cost gate)
```

Each transition is an event (`MissionScoped`, `MissionPlanned`, `TasksAssigned`, `DeliberationOpened`, `CheckpointRequested`, `MissionSynthesized`, `MissionReviewed`, `MissionDelivered`, `MissionEvolved`, `MissionClosed`).

## 5. Department Lifecycle

```
SPAWNED → BRIEFED (charter + task slice + memory) → WORKING (role turns, tool calls)
        → COORDINATING (cross-dept deps via bus) → REPORTING (results to blackboard) → IDLE/RETIRED
```

Departments are **dynamically staffed**: the Conductor may spawn a department only if the mission needs it (a marketing mission won't spawn Legal unless a compliance task appears). Spawning/retiring emits events so the org chart animates as the org "wakes up" the right teams.

## 6. Communication Protocol — BACHU Message Protocol (BMP)

Every inter-actor message is a typed envelope (the unit that also streams to the UI):

```jsonc
{
  "msg_id": "uuid",
  "mission_id": "uuid",
  "org_id": "uuid",
  "from": { "actor": "role:staff-engineer", "dept": "engineering" },
  "to":   { "actor": "dept:engineering" | "broadcast" | "role:..." },
  "intent": "propose | critique | revise | delegate | report | ask | answer | vote | escalate | inform",
  "payload": { /* structured, intent-specific schema */ },
  "refs": ["msg_id", "artifact_id", "memory_id"],   // provenance / threading
  "confidence": 0.0,                                  // self-rated, used in weighting
  "cost": { "tokens_in": 0, "tokens_out": 0, "usd": 0.0 },
  "ts": "iso8601",
  "version": 1
}
```

**Why typed intents:** they make conversation *machine-routable and governable*. The scheduler can react to `escalate`/`vote` structurally; the UI can render `critique` differently from `report`; budgets attach to messages. This is the difference between "agents chatting" and "an organization with a protocol."

## 7. Deliberation Protocol (debate → decision)

Triggered by: (a) conflicting `propose` messages, (b) an explicit decision node in the plan, or (c) a Critic rejection that needs a call.

```
1. FRAME      DeliberationChair states the question + options + decision rule (from DNA).
2. PROPOSE    Each relevant Role submits a position w/ rationale + confidence (parallel).
3. CRITIQUE   Roles critique others' positions (bounded rounds; Critic actor injects steelman/red-team).
4. REVISE     Roles may update positions given critiques (convergence check).
5. VOTE       Votes cast per DNA voting policy.
6. DECIDE     Tally → Decision; record dissent.
7. RECORD     Emit DecisionMade with full transcript, vote tally, dissent, and provenance.
```

**Voting policies (from Org DNA):**
- `consensus` — proceed only above an agreement threshold (e.g., 0.75); else escalate.
- `weighted_expertise` — votes weighted by role expertise relevance to the question.
- `chair_decides` — debate informs, the department chair (or CEO role) calls it.
- `democratic` — one role, one vote, majority wins.
- `human_required` — high-stakes classes always escalate to a human checkpoint.

**Conflict resolution / tie-breaking ladder:**
1. Apply DNA voting policy.
2. If unresolved → expertise-weighted re-tally.
3. Still tied or below threshold → **chair tiebreak** (CEO/lead role).
4. Risk class ≥ threshold or chair declines → **escalate to human checkpoint**.

**Bounded:** each deliberation has a max-rounds and max-cost budget. Hitting the budget forces resolution via the ladder rather than looping. **Why:** prevents the classic multi-agent failure of endless polite agreement or endless disagreement; debate must *terminate in a recorded decision*.

**Anti-theater guard:** the Critic actor scores whether the debate actually changed the leading proposal. If debates never change outcomes, they're suppressed for that mission class (saves cost, keeps debate meaningful) — a metric we track (PRD §11).

## 8. Human Intervention Model

Humans are a first-class actor (`HumanLiaison` proxies the user into the org graph):

- **Checkpoints (gates):** the plan marks gates (e.g., "before sending external comms," "before spending"). Mission enters `AWAITING_HUMAN`; UI shows context + options (approve / redirect / edit / veto).
- **Interjection (async):** the user can post a BMP `inform`/`ask` into any department channel mid-mission; the target actor incorporates it on its next turn.
- **Veto:** user can hard-stop a task, decision, or the mission. Emits `HumanVetoed`; kernel unwinds gracefully.
- **Redirect:** user edits the goal/constraints; Conductor re-plans from current state (no full restart).

All interventions are events → fully audited, and they feed Reflection (the org learns the user's preferences over time).

## 9. Tool Calling

- Tools are declared with JSON schemas; the provider adapter exposes them to the model as tool-use.
- Tool calls are **events** (`ToolCallRequested` → `ToolCallCompleted`/`Failed`) so they're audited, streamed, and replayable.
- Execution is **sandboxed** (see `SECURITY.md`); results return as structured artifacts onto the blackboard.
- Per-role tool **allowlists** enforce least privilege (a Legal role can't run shell; an Engineer can't email customers without a gate).

## 10. Structured Outputs

- Every role turn ends in a **structured envelope** (BMP payload conforming to an intent schema), not free prose. Prose for humans rides in a `display` field; the machine-actionable result is typed.
- Enforced via tool/function-calling with schema validation + a repair step (re-ask on invalid JSON, bounded retries).
- **Why:** structured outputs make routing, voting, artifact extraction, and UI rendering deterministic, and make memory writes clean.

## 11. Memory Interaction

- **On staffing:** roles receive a **memory recall bundle** (relevant episodic events, semantic facts, applicable procedural playbooks) scoped to org + task.
- **During execution:** significant findings are written to the blackboard and flagged for episodic capture.
- **On EVOLVING:** Reflection consolidates the mission into episodic memory, distills durable facts into semantic memory + knowledge graph, extracts reusable playbooks into procedural memory, and proposes DNA deltas. (Mechanics in `MEMORY_ENGINE.md`.)

## 12. Budgets, Limits, and Safety Rails

- **Turn budget** per mission and per deliberation.
- **Cost budget** with a soft-pause → human-approval gate.
- **Wall-clock budget** with graceful partial delivery.
- **Loop detection:** repeated near-identical turns short-circuit to escalation.
- **Kill switch:** any mission can be paused/cancelled; state is preserved for resume or audit.

## 13. Extensibility

- **New department types / roles:** data-driven (templates), no kernel change.
- **New voting policies:** registered strategies behind the `VotingPolicy` interface.
- **New tools:** schema + sandboxed handler; auto-exposed via the adapter.
- **New model providers:** implement the `ProviderAdapter` interface (`AI_ENGINE.md`).
- **New mission patterns:** the Conductor's planner is prompt+policy driven, tunable per DNA.

## 14. Reference Interfaces (illustrative, not implementation)

```python
class Actor(Protocol):
    id: str
    async def handle(self, msg: BMP) -> list[Event]: ...   # pure-ish: returns events to append

class VotingPolicy(Protocol):
    def tally(self, votes: list[Vote], context: DeliberationContext) -> Decision: ...

class ProviderAdapter(Protocol):
    async def stream(self, req: ModelRequest) -> AsyncIterator[ModelChunk]: ...
    async def call_with_tools(self, req: ModelRequest, tools: list[ToolSpec]) -> ToolResult: ...

class Kernel:
    async def submit(self, cmd: Command) -> MissionId: ...
    async def resume(self, mission_id, intervention: Intervention) -> None: ...
    def project(self, event: Event) -> None: ...           # update read models
```

> The kernel is small on purpose. Its power is the *model* (actors + blackboard + events + DNA-governed deliberation), not lines of code.
