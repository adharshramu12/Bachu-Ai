# BACHU — Memory Engine

**"Organizations remember."** The Memory Engine is what turns a crew of agents into an institution that compounds. It is the data moat: lived organizational memory that no competitor can clone. Companion: `KNOWLEDGE_GRAPH.md` (the structured/relational half of memory).

---

## 1. The Four Tiers

BACHU models organizational memory the way cognitive science and real companies do — not as one vector blob, but as distinct, purpose-built tiers:

| Tier | Analogy | Contents | Store | Lifetime |
|---|---|---|---|---|
| **Working** | Short-term/scratchpad | Current mission's live context, blackboard refs, in-flight threads | Redis | Mission-scoped (TTL) |
| **Episodic** | Autobiographical memory | "What happened": missions, decisions, debates, dissent, outcomes | Postgres (event log) + pgvector | Durable |
| **Semantic** | Knowledge/facts | Distilled, durable facts about the world & the org's domain | Postgres + pgvector + Knowledge Graph | Durable |
| **Procedural** | Skills/habits | Reusable playbooks: "when X, this department sequence worked" | Postgres + vector | Durable |

**Why four tiers, not one RAG store:** different recall needs. Planning needs *procedural* ("how did we do this before?"). Decisions need *episodic* ("what did we decide last time and why?"). Grounding needs *semantic* ("what's true about this domain?"). Execution needs *working* ("what's on the blackboard right now?"). A single vector store conflates these and retrieves mush.

## 2. What Gets Remembered

- **Episodic:** every mission's distilled trace — goal, plan, key decisions (with vote tallies + dissent), interventions, outcome score. Grounded in the event log (provenance = event IDs).
- **Semantic:** durable facts surfaced during missions ("Customer segment A churns on pricing," "Our infra is on Postgres"), promoted to the Knowledge Graph with sources.
- **Procedural:** successful patterns abstracted into playbooks (department sequences, deliberation shortcuts, tool recipes) with a success-rate stat.
- **Preferences:** the user's revealed preferences from interventions ("always gate external comms," "prefers terse summaries") — feeds DNA + recall.

## 3. Write Path (curated, not raw)

Agents **propose** memory; they don't write durable memory directly. Writes are curated during the `EVOLVING` step to prevent pollution:

```
mission runs ──► candidate memories flagged on blackboard (by agents/Critic)
            │
   EVOLVING ▼
   1. DEDUP        — semantic dedup vs existing memory (don't store the 50th copy of a fact)
   2. SCORE        — importance × confidence × novelty; drop low-value noise
   3. DISTILL      — summarize episodic; extract semantic facts; abstract procedural playbooks
   4. GROUND       — attach provenance (event IDs, tool sources, mission_id)
   5. RESOLVE      — reconcile contradictions (new fact vs old) → supersede or flag conflict
   6. WRITE        — persist to the right tier(s) + embed for retrieval + update Knowledge Graph
   7. DECAY        — schedule importance decay / consolidation
```

**Why curated:** uncurated agent self-writes lead to memory pollution, contradiction, and "hallucinated history." Curation + provenance is the difference between *institutional memory* and *a junk drawer*.

## 4. Read Path (scoped, ranked, budgeted)

On staffing and on demand, the kernel builds a **recall bundle** for an agent:

```
query = task spec + role expertise + department charter
   ▼
1. RETRIEVE   — hybrid search per tier:
                  • vector similarity (pgvector)  +  keyword/BM25  +  graph expansion (KG)
2. FILTER     — scope to org (+ optional dept); apply recency & importance weights
3. RANK       — relevance × importance × recency × source-trust
4. BUDGET     — truncate to a token budget (never dump the whole memory)
5. ASSEMBLE   — format with provenance tags so the agent (and UI) can cite sources
```

- **Hybrid retrieval** (vector + keyword + graph) beats pure vector — exact terms and relationship traversal matter as much as fuzzy similarity.
- **Provenance in the bundle** lets the UI show "this agent recalled X from mission #42" — recall is *witnessable*, which is core to legibility and trust.

## 5. Consolidation & Forgetting

- **Consolidation:** periodically (and during reflection), related episodic memories are summarized into higher-level semantic memory ("across 8 missions, pricing objections recur") — mirrors human memory consolidation, keeps recall efficient.
- **Decay:** importance scores decay over time unless reinforced by reuse; low-importance, unused memories are archived (not hard-deleted — auditability).
- **Conflict resolution:** contradictory facts are versioned with `supersedes` links; the KG keeps the lineage. Agents see the current fact + can inspect history.

**Why forgetting is a feature:** an org that remembers *everything equally* retrieves poorly and reasons worse. Selective salience is what makes memory useful at scale.

## 6. Compounding (the whole point)

The success metric (PRD §11) is that mission N is better than mission 1 *because of* memory:
- **Procedural reuse** shortcuts planning (skip re-deriving a known-good approach).
- **Episodic recall** avoids relitigating settled decisions and repeats winning ones.
- **Semantic grounding** reduces re-research and hallucination.
- **Preference memory** means fewer human corrections over time.

We **measure** this: track recall hit-rate, planning-time reduction, and quality-score lift attributable to memory.

## 7. Storage & Tech

- **Postgres + pgvector** — single store for episodic records, semantic facts, procedural playbooks, and their embeddings; event log is the episodic substrate. (Schema in `DATABASE.md`.)
- **Redis** — working memory + recall cache (hot bundles cached per mission).
- **Embeddings** — via the provider adapter (model-agnostic); embedding model versioned (re-embed on upgrade).
- **Scale path:** if pgvector saturates, move vectors to a dedicated store (e.g., a managed vector DB) behind the same `MemoryStore` interface — the kernel doesn't change.

```python
class MemoryStore(Protocol):
    async def recall(self, query: RecallQuery, budget: TokenBudget) -> RecallBundle: ...
    async def write(self, candidates: list[MemoryCandidate]) -> list[MemoryId]: ...
    async def consolidate(self, org_id: str) -> None: ...
```

## 8. Privacy, Tenancy & Governance

- **Hard tenant isolation:** every memory row carries `org_id`; every query is org-scoped. No cross-org leakage by construction.
- **Right to forget:** memory can be purged per org/user for compliance (with an audit record of the purge).
- **Provenance & explainability:** any recalled item traces to its source events/tools — required for enterprise trust and for debugging "why did the org think that?"
- **No cross-org learning without explicit opt-in** (and only via privacy-safe distillation) — see `SECURITY.md`.

## 9. Trade-offs & Alternatives

- **Alternative:** single RAG vector store. **Rejected** — conflates recall needs; poor for procedural/decision recall; no provenance discipline.
- **Alternative:** stuff everything in the context window ("long-context as memory"). **Rejected** — doesn't persist across missions, doesn't compound, doesn't scale in cost, and isn't curated/auditable.
- **Trade-off:** curated writes add a reflection step (latency/cost at mission end). **Accepted** — memory quality is the moat; paying at write-time keeps read-time clean and trustworthy.
- **Trade-off:** four tiers add modeling complexity. **Accepted** — it's the difference between an institution and a chatbot with notes.

## 10. Open Questions (`DECISIONS.md`)

- Optimal decay curves per tier.
- When to promote semantic facts to the Knowledge Graph automatically vs. on reuse.
- Embedding-model upgrade strategy (lazy re-embed vs. full re-index).
