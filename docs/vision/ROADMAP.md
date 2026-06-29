# BACHU — Roadmap

**Scope:** Phased plan from hackathon MVP to platform, with the strategic logic behind the sequence. Each phase has a thesis, scope, and a graduation metric. Detailed engineering tasks for Phase 0 are in `TASKS.md`.

---

## Sequencing Logic

We build in the order that **maximizes differentiation per unit of effort** and de-risks the riskiest assumptions first:
1. Prove the *experience* (watchable, debating org) — the category signal.
2. Prove *compounding* (memory + evolution) — the moat.
3. Prove *governance* (audit, RBAC, checkpoints) — the enterprise unlock.
4. Prove *distribution* (templates, marketplace) — the network effect.

---

## Phase 0 — Hackathon MVP (now → demo)
**Thesis:** Make a judge say "this is a new category" in 4 minutes.

**Scope:**
- Found an org from a DNA template (+ suggested departments).
- BACHU Orchestration Kernel: mission lifecycle through ≥3 departments with **one visible debate + vote** and **one human checkpoint**.
- Living Mission View: animated org chart, live channels, decision log, artifact panel, timeline replay.
- Event-sourced core (Postgres) + Redis Streams bus + WS realtime.
- Persistent memory: a **second related mission visibly recalls** prior decisions/playbook.
- One downloadable deliverable + visible cost/time.
- Golden demo seed + recorded fallback.

**Graduation:** live end-to-end demo (found → mission → debate → checkpoint → deliver → recall) under 5 min, zero hard crashes.

**Explicitly deferred:** auth/multi-tenant polish, full tool framework, KG browser depth, DNA auto-evolution UI.

---

## Phase 1 — 0→1 Product (weeks 1–8 post-hackathon)
**Thesis:** Turn the demo into something a real user runs weekly.

**Scope:**
- **Auth + multi-tenancy + RBAC** (Owner/Admin/Operator/Viewer/Auditor); org portfolio.
- **Org persistence & management:** edit departments/roles, fork orgs.
- **Memory Engine v1:** four tiers, curated writes, hybrid recall, provenance UI.
- **Knowledge Graph browser** (the Knowledge Map screen).
- **DNA evolution loop** visible across missions + DNA changelog with rollback.
- **Tool framework v1:** web.search + sandboxed code exec + 1–2 connectors, least-privilege allowlists.
- Observability + LLM tracing + cost dashboards; budgets enforced.

**Graduation (PRD §11):** ≥40% of new users run ≥2 missions on the same org in 7 days; mission-5 quality > mission-1 by ≥20% (judge-rated).

---

## Phase 2 — Trust & Depth (months 3–6)
**Thesis:** Make it good enough to *own a function*, not just demo one.

**Scope:**
- Deliberation v2: richer voting policies, reputation-weighted voting, anti-theater tuning.
- Memory v2: consolidation, decay tuning, contradiction resolution UX.
- Always-on orgs (optional): orgs that run continuous/triggered missions (cron/webhook/event-driven).
- Connector library (Slack, GitHub, Notion, email, drive) with scoped OAuth.
- Eval harness productized: per-org quality tracking, drift alerts.
- Collaboration: multiple humans watching/governing one mission (presence, roles).

**Graduation:** first orgs with ≥1 mission/week at week 4 (retention ≥25%); first paying teams.

---

## Phase 3 — Enterprise (months 6–12)
**Thesis:** Pass security review; let a VP hand a workflow to BACHU.

**Scope:**
- SSO/SAML + SCIM; per-tenant encryption; data residency (region-pinned orgs).
- SOC 2 Type II; GDPR/CCPA tooling (purge, DPA); full audit/export.
- On-prem/VPC deployment option for regulated buyers.
- Advanced governance: approval workflows, policy-as-code for checkpoint classes, spend governance.
- Firecracker tool sandbox at scale; SLAs.

**Graduation:** first enterprise contracts; security review passed; net revenue retention > 110%.

---

## Phase 4 — Platform & Marketplace (year 2)
**Thesis:** Turn great organizations into a distributable, networked asset.

**Scope:**
- **Org/DNA marketplace:** publish, fork, and monetize org blueprints and role templates (versioned).
- **Developer platform:** SDK + webhooks + custom tools/connectors; build vertical orgs on BACHU.
- **Cross-org learning (opt-in, privacy-safe):** distilled best-practice playbooks improve everyone without sharing raw memory.
- Vertical org packs (Support Org, Research Org, Growth Org) as products.

**Graduation:** marketplace GMV; third-party-built orgs in production; ecosystem flywheel.

---

## Phase 5 — The Operating System for Autonomous Organizations (year 2+)
**Thesis:** BACHU becomes the default substrate for standing up thinking organizations.

**Scope:** multi-org "holdings," inter-org collaboration (orgs that contract other orgs), per-org distillation/fine-tuning of frequent playbooks, agentic economy primitives, and the institutional-memory data network as the durable moat.

---

## Moats by Phase

| Phase | Moat being built |
|---|---|
| 0–1 | Experience + custom kernel (hard to copy convincingly) |
| 2 | Compounding institutional memory per org (non-cloneable data) |
| 3 | Enterprise trust + audit posture (switching cost) |
| 4 | Marketplace network effects (supply + demand) |
| 5 | Cross-org learning network + lived-memory data moat |

## Bets & Risks (tracked in `DECISIONS.md`)

- **Always-on vs. invoked orgs** — start invoked; add always-on in Phase 2 (cost/safety reasons).
- **Pricing unit** — likely per-org + usage; validated in Phase 1–2.
- **How aggressive DNA evolution should be** — conservative default; loosen with evidence.
- **Build vs. partner on connectors** — partner/integrate early (don't rebuild Zapier), invest in BACHU-native tools.
