# BACHU — Knowledge Graph

**The structured half of organizational memory.** Where the Memory Engine (`MEMORY_ENGINE.md`) handles narrative and similarity-based recall, the Knowledge Graph (KG) captures **entities and their relationships** — enabling traversal, reasoning over connections, and a browsable map of everything the organization knows.

---

## 1. Why a Graph (and not just vectors)

Vector recall answers *"what's similar to this?"* It cannot answer *"what decisions depended on this assumption?"*, *"which artifacts did this mission produce?"*, or *"who argued against this and why?"* Those are **relationship queries**. Organizations run on relationships — between people, decisions, projects, facts, and artifacts — so the org's knowledge must be a graph.

The KG also powers the **legibility** pillar: it's the substrate for a UI where a user can click a decision and traverse to its rationale, its dissenters, the facts it relied on, and the artifacts it produced.

## 2. Ontology (node & edge types)

**Node types:**
```
Organization, Department, Role, Mission, Task, Decision, Argument,
Artifact, Fact (semantic), Playbook (procedural), Entity (external: person/company/product/concept),
Tool, Source (citation), HumanIntervention, DnaVersion
```

**Edge types (relationships):**
```
(Mission)        -[:DECOMPOSED_INTO]->     (Task)
(Task)           -[:ASSIGNED_TO]->         (Role)
(Role)           -[:MEMBER_OF]->           (Department)
(Decision)       -[:MADE_IN]->             (Deliberation/Mission)
(Decision)       -[:BASED_ON]->            (Fact | Artifact | Source)
(Argument)       -[:SUPPORTS | :OPPOSES]-> (Decision)
(Role)           -[:ARGUED]->              (Argument)
(Mission)        -[:PRODUCED]->            (Artifact)
(Fact)           -[:SUPERSEDES]->          (Fact)            // contradiction lineage
(Fact)           -[:CITES]->               (Source)
(Playbook)       -[:DERIVED_FROM]->        (Mission)
(Entity)         -[:RELATES_TO]->          (Entity)         // typed: competitor_of, depends_on, ...
(HumanIntervention)-[:ALTERED]->           (Decision | Mission)
(DnaVersion)     -[:EVOLVED_FROM]->        (DnaVersion)
```

Every node and edge carries **provenance** (`source_event_id`, `mission_id`, `confidence`, `created_at`) — nothing in the graph is unsourced.

## 3. What the Graph Enables

- **Decision archaeology:** "Why did we choose Postgres?" → traverse `Decision -BASED_ON-> Fact/Source` and `Argument -SUPPORTS/OPPOSES->`.
- **Impact analysis:** "This fact changed — what decisions relied on it?" → reverse-traverse `BASED_ON`.
- **Cross-mission reasoning:** "Have we dealt with this entity before?" → entity node's mission history.
- **Procedural retrieval:** "What playbook fits this mission shape?" → match Mission patterns to `Playbook -DERIVED_FROM->`.
- **Org self-knowledge:** "Who/what does this org know about?" → the entity neighborhood.
- **Contradiction handling:** `SUPERSEDES` chains keep fact lineage so the org reasons over the *current* truth while retaining history.

## 4. Storage Strategy

**MVP — relational graph in Postgres:**
```
nodes(id, org_id, type, label, props jsonb, embedding vector, provenance jsonb, created_at)
edges(id, org_id, src_id, dst_id, type, props jsonb, confidence, provenance jsonb, created_at)
```
- Adjacency via indexed `edges`; recursive CTEs for bounded traversal; pgvector on nodes for "semantic + graph" hybrid retrieval.
- **Why relational first:** zero new infrastructure (Postgres already core), good enough for org-scale graphs, and it keeps tenancy/transactions unified with the rest of the system.

**Scale path — dedicated graph DB:** if traversal depth/volume outgrows recursive CTEs, move to a property-graph DB (e.g., Neo4j / Memgraph / Neptune) behind the same `GraphStore` interface. The kernel and memory engine don't change.

```python
class GraphStore(Protocol):
    async def upsert_node(self, n: Node) -> NodeId: ...
    async def upsert_edge(self, e: Edge) -> EdgeId: ...
    async def neighbors(self, node_id, edge_types, depth, budget) -> Subgraph: ...
    async def hybrid_search(self, query, k, expand_depth) -> Subgraph: ...
```

## 5. Construction (how the graph gets built)

The KG is populated during the Memory write path (`MEMORY_ENGINE.md` §3), not by a separate pipeline:

```
EVOLVING step:
  • Decisions/Arguments/Artifacts from the mission → nodes + edges (structure is already typed via BMP)
  • Extracted semantic facts → Fact nodes, linked to Sources and the Decisions that used them
  • Entity extraction (NER over findings) → Entity nodes + typed RELATES_TO edges (dedup against existing)
  • Successful patterns → Playbook nodes linked DERIVED_FROM the mission
  • Contradictions → SUPERSEDES edges
```

Because BMP messages are already **structured and typed**, much of the graph structure is captured *for free* from the event stream — we don't have to re-extract relationships from prose.

## 6. Retrieval: Graph + Vector Hybrid

The strongest recall combines both:
1. **Vector seed:** find the top-k semantically relevant nodes (pgvector).
2. **Graph expand:** traverse N hops from those seeds along relevant edge types.
3. **Rank & budget:** score the subgraph by relevance × provenance-confidence × recency; truncate to budget.
4. **Serialize:** hand the agent a compact, provenance-tagged subgraph summary.

This answers both "what's similar" and "what's connected," which neither method does alone.

## 7. UI: The Knowledge Map

A first-class screen (`UI_UX.md`): an interactive, filterable graph of the org's knowledge — click a Decision to see its rationale, dissent, and dependencies; click an Entity to see its history; watch new nodes appear *live* as a mission runs. This turns "the org remembers" from a claim into something the user can **see and explore** — a major demo and trust asset.

## 8. Governance, Tenancy, Quality

- **Tenant isolation:** every node/edge carries `org_id`; all queries org-scoped.
- **Provenance-or-it-didn't-happen:** unsourced nodes are not admitted to the durable graph (they stay as low-confidence candidates).
- **Confidence + decay:** edges/nodes carry confidence; unreinforced low-confidence items decay/archive.
- **Right to forget:** subgraph purge per compliance, with an audit record.

## 9. Trade-offs & Alternatives

- **Alternative:** vectors only. **Rejected** — can't do relationship/impact/decision-lineage queries that are core to org reasoning and legibility.
- **Alternative:** graph DB from day one. **Rejected for MVP** — operational overhead and a second source of truth; Postgres recursive CTEs cover org-scale needs initially.
- **Trade-off:** dual representation (vectors + graph) adds write-time work. **Accepted** — hybrid retrieval quality and the Knowledge Map UX are worth it, and both are populated in the same reflection pass.

## 10. Open Questions (`DECISIONS.md`)

- Threshold for promoting a candidate fact into the durable KG (on first observation vs. on reuse).
- Entity resolution strategy (how aggressively to merge near-duplicate entities).
- When to graduate from Postgres-graph to a dedicated graph engine (define the load trigger).
