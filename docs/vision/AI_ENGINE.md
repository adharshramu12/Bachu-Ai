# BACHU — AI Engine

**Scope:** Model strategy, the provider adapter, prompting architecture, structured outputs, streaming, cost/latency control, evaluation, and the Evolution loop. The kernel that *uses* this engine is specified in `ORCHESTRATOR.md`.

---

## 1. Principles

1. **Model-agnostic core, Claude-optimized default.** The kernel never imports a vendor SDK; it talks to a `ProviderAdapter`.
2. **Right model for the job.** Tier by stakes, not habit.
3. **Streaming-first.** Tokens flow to the UI as they're produced; latency is a UX problem, solved by streaming + parallelism.
4. **Structured by default.** Machine-actionable outputs via tool-calling + schema validation.
5. **Grounded.** Memory and tool results carry provenance; the engine cites, it doesn't fabricate.
6. **Budgeted.** Every call is metered; budgets are enforced by the kernel.

## 2. Model Tiering

| Tier | Default model | Used for | Why |
|---|---|---|---|
| **Reasoner** | **Claude Opus 4.8** | High-stakes deliberation, final synthesis, risky decisions, complex planning | Deepest reasoning where a wrong call is expensive |
| **Worker** | **Claude Sonnet 4.6** | Most role turns, drafting, critique, tool-use loops | Best cost/quality balance for the bulk of work |
| **Router** | **Claude Haiku 4.5** | Classification, mission scoping triage, intent tagging, cheap critique pre-pass, summarization | Fast + cheap for high-volume narrow tasks |

- **Model IDs:** `claude-opus-4-8`, `claude-sonnet-4-6`, `claude-haiku-4-5-20251001`. (Fable 5 = `claude-fable-5` available as an alternate Reasoner.)
- **Tier selection** is policy-driven per role + task risk class, overridable by Org DNA (a "high-rigor" DNA pushes more turns to Opus; a "scrappy" DNA pushes to Haiku/Sonnet).
- **Escalation:** a Worker turn can request escalation to Reasoner when self-confidence is low or stakes flagged.

**Trade-off:** tiering adds routing complexity and the risk of under-powering a turn. **Mitigation:** confidence-based escalation + Critic gates catch under-powered outputs before they reach the user.

## 3. Provider Adapter

A thin interface isolating all model specifics:

```python
class ProviderAdapter(Protocol):
    async def stream(self, req: ModelRequest) -> AsyncIterator[ModelChunk]: ...
    async def call_with_tools(self, req: ModelRequest, tools: list[ToolSpec]) -> ToolResult: ...
    def count_tokens(self, req: ModelRequest) -> int: ...
    capabilities: ProviderCapabilities   # streaming, tool_use, prompt_caching, max_context, vision
```

- **Normalizes:** streaming chunk shapes, tool-call formats, system/role message conventions, stop reasons, and usage/cost reporting.
- **ClaudeAdapter** is the default implementation (uses the Anthropic Messages API, tool use, and prompt caching). Additional adapters can be added without touching the kernel.
- **Why an adapter, not direct calls:** vendor-independence is a strategic requirement (negotiating leverage, redundancy, and "model-agnostic" is a real enterprise ask). **Trade-off:** a least-common-denominator risk — mitigated by a `capabilities` flag so the kernel can opportunistically use provider-specific features (e.g., prompt caching) when present.

## 4. Prompting Architecture (layered context assembly)

Each role turn's prompt is **composed**, not hand-written, from layers (cheap/static layers are cache-friendly and placed first):

```
[1] Platform preamble        — BACHU rules, BMP protocol, output contract        (static, cached)
[2] Org DNA preamble         — values, risk tolerance, decision/comm style       (org-static, cached)
[3] Department charter        — mission of this department                        (cached per dept)
[4] Role identity            — title, expertise, voice, tool allowlist           (cached per role)
[5] Memory recall bundle     — episodic/semantic/procedural, with provenance     (per task)
[6] Mission + task spec      — goal, constraints, success criteria               (per mission)
[7] Blackboard slice         — relevant current artifacts/drafts                 (live)
[8] Conversation/thread      — recent BMP messages in this thread                (live)
[9] Output contract          — the exact structured schema to return             (static, cached)
```

- **Prompt caching:** layers 1–4 and 9 are stable across many turns → cached to cut cost/latency dramatically.
- **Context budgeting:** the memory recall bundle (layer 5) is rank-and-truncate to a token budget; the blackboard slice is relevance-filtered. We never dump the whole org's memory into a prompt.

## 5. Structured Outputs

- Roles return **BMP payloads** conforming to an intent schema (propose/critique/vote/report/...), produced via tool/function-calling.
- **Validation + repair:** outputs are schema-validated; on failure, a bounded "repair" re-ask is issued. Persistent failure → `TaskFailed` + reroute.
- A human-readable `display` string rides alongside the structured fields for the UI.
- **Why:** deterministic routing, clean memory writes, and reliable UI rendering depend on structure; free-form prose is unroutable.

## 6. Streaming

- **Provider → kernel:** token/chunk stream + tool-call deltas.
- **Kernel → bus:** chunks are emitted as `AgentMessageDelta` events (coalesced to avoid event storms — e.g., flush every N tokens or M ms).
- **Bus → client:** WS forwards deltas; the UI renders live "typing," partial artifacts, and live reasoning. (Transport details in `WEBSOCKET.md`.)
- **Why streaming-first:** in a multi-turn org, total latency is high; streaming makes the org feel *alive and fast* even when a full mission takes minutes. Perceived performance is the product.

## 7. Cost & Latency Control

| Lever | Mechanism |
|---|---|
| **Tiering** | Cheapest sufficient model per turn (§2) |
| **Prompt caching** | Static preamble layers cached (§4) |
| **Parallelism** | Independent departments/roles run concurrently (cuts wall-clock) |
| **Early-stop** | Deliberation halts on consensus threshold; synthesis stops when criteria met |
| **Budget caps** | Per-mission/per-deliberation turn + cost ceilings (kernel-enforced) |
| **Coalescing** | Batch/cache identical sub-queries (e.g., repeated memory lookups) |
| **Truncation** | Rank-and-truncate memory recall and blackboard slices |
| **Critic pre-pass** | Cheap Haiku triage filters low-value debate before spending Opus |

Cost is **surfaced to the user per mission** — transparency is a trust feature and a guardrail.

## 8. Evaluation & Quality

- **Golden missions:** recorded event logs + expected-outcome rubrics; replayed in CI against recorded model responses (deterministic) and periodically against live models (drift detection).
- **LLM-as-judge:** a rubric-scored critic evaluates mission deliverables (correctness, completeness, adherence to constraints). Used for the "compounding quality" metric (PRD §11).
- **Regression gates:** prompt/template changes must not regress golden-mission scores beyond a threshold.
- **Tracing:** every turn logged to LLM tracing (Langfuse) with prompt, response, tokens, cost, latency, role, mission — the substrate for evals and debugging.

## 9. The Evolution Loop (what makes the org *learn*)

Runs in the `EVOLVING` state after each mission:

```
1. SCORE        Outcome scored (success criteria + LLM-judge + any human rating).
2. EPISODIC     Mission distilled into an episodic memory record (what happened, decisions, dissent).
3. SEMANTIC     Durable facts extracted → semantic memory + knowledge graph (with provenance).
4. PROCEDURAL   Reusable patterns extracted → playbooks ("when X, this department sequence worked").
5. DNA DELTA    Propose adjustments to DNA (e.g., raise rigor if review bounced a lot; adjust which
                department leads a mission class) — conservative, bounded, and *reviewable*.
6. APPLY        DNA deltas applied per policy: auto for low-risk traits, human-approved for governance traits.
```

- **Guardrails on DNA mutation:** changes are small-step, bounded, reversible (versioned), and never silently alter governance/safety traits without approval. (See `ORGANIZATION_DNA.md` §Evolution.)
- **Why this is the moat:** the engine doesn't just answer — it *accrues* an organization's lived experience. Mission 100 is measurably better than mission 1, and that compounding is non-cloneable.

## 10. Safety & Alignment

- **Tool least-privilege** per role; risky tools gated behind human checkpoints.
- **Output safety pass** on external-facing artifacts (no leaking secrets/PII; policy filters).
- **Provenance everywhere:** claims trace to memory/tool sources; the UI can show "why."
- **No silent autonomy on irreversible actions:** spending, external comms, and data deletion are checkpoint classes by default.

## 11. Open Questions (tracked in `DECISIONS.md`)

- Per-org fine-tuning/distillation of frequent playbooks once data volume justifies it?
- Confidence calibration: how much to trust self-rated confidence for escalation/voting weight?
- Default DNA mutation aggressiveness (bias conservative; expose as a dial).
