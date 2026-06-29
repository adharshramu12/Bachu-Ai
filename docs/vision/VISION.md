# BACHU — Vision

> **The First Living Organization Platform.**
> You don't build an agent. You found a company that thinks, debates, remembers, and evolves.

---

## 1. The One-Sentence Thesis

The next platform shift in AI is not smarter single agents — it is **durable, self-improving organizations of agents** that accumulate institutional knowledge and operate continuously, the way real companies do. BACHU is the runtime, IDE, and observability surface for that primitive.

## 2. Why Now

Three curves crossed in the last 18 months:

1. **Models became good enough to specialize.** A Claude-class model can convincingly hold a role (Staff Engineer, CFO, General Counsel) with the right context. Role fidelity is now a prompt-and-memory problem, not a capability ceiling.
2. **Multi-agent frameworks proved the *mechanic* but not the *product*.** CrewAI, AutoGen, and LangGraph showed agents can talk. They did **not** solve persistence, governance, institutional memory, or a human-legible real-time experience. They are libraries, not organizations.
3. **Enterprises want outcomes, not chatbots.** The buyer no longer wants "a copilot." They want "a team that owns this function." That is an organizational abstraction, not a conversational one.

BACHU is built for the third curve while everyone else is still selling the second.

## 3. What Makes It "Living"

An organization in BACHU exhibits five properties that a prompt or a one-shot crew cannot:

| Property | Conventional multi-agent | BACHU |
|---|---|---|
| **Persistence** | State dies with the run | Org, memory, and knowledge survive indefinitely |
| **Identity** | Agents are config | Org has heritable **DNA** — values, risk tolerance, decision style |
| **Deliberation** | Sequential hand-offs | Structured **debate + voting** as primitives |
| **Memory** | Context window | Multi-tier organizational memory + knowledge graph |
| **Evolution** | Static | Post-mission **reflection** mutates memory and tunes DNA |

The felt experience: a user watches a *company* receive a mission, route it to the right department, argue about the approach, converge on a decision, produce work, and get *measurably better* the next time. It should feel less like prompting a model and more like **watching a Slack + Linear + boardroom of a high-performing startup, sped up.**

## 4. The Three Audiences (and the same core)

- **Hackathon judges** — need a 4-minute "holy sh*t" moment. BACHU delivers a *visible, real-time organism* on screen. (See `DEMO.md`.)
- **Enterprises** — need a function owned end-to-end with governance, audit, and memory. BACHU delivers an auditable org with RBAC, replayable event logs, and human checkpoints. (See `SECURITY.md`, `EVENT_BUS.md`.)
- **Future startup / platform** — need a defensible category. BACHU owns "Organization-as-Software": the org marketplace, DNA templates, and the institutional-memory data moat. (See `ROADMAP.md`.)

One architecture serves all three because the differentiator — **persistent, governed, evolving organizations** — is exactly what each audience values, at a different time horizon.

## 5. North-Star Principles

1. **The org is the product, not the agent.** Every API, schema, and screen is org-first.
2. **Everything is an event.** No state changes off the record. Observability and audit are free consequences, not features.
3. **Legibility beats autonomy.** A user must always be able to see *who decided what and why*. Magic that can't be inspected is a liability in the enterprise.
4. **Memory compounds.** The 100th mission must be visibly better than the 1st. If it isn't, we've built a crew, not an organization.
5. **Humans are a role, not an interruption.** Human intervention is a first-class participant in the org graph, not an exception path.
6. **Model-agnostic core, Claude-optimized default.** The kernel never hard-codes a vendor; defaults are tuned for the latest Claude family.

## 6. What BACHU Is Not

- ❌ A chatbot or a chat wrapper.
- ❌ A thin orchestration over CrewAI/AutoGen/LangGraph (we replace the kernel — see `ORCHESTRATOR.md` §2).
- ❌ A prompt-template marketplace.
- ❌ An "AI employee" gimmick. We sell *organizations*, which is a strictly larger and more defensible unit.

## 7. The 5-Year Picture

A world where founding a company-grade capability is a 10-minute act: pick a DNA, hire departments, give it a mission, and let it run. BACHU becomes the **operating system for autonomous organizations** — with a marketplace of org templates, a network effect on institutional memory, and an audit/governance layer that makes regulators comfortable. The data moat is not the models; it is the **lived organizational memory** that no competitor can clone.

> If Stripe made moving money a few lines of code, BACHU makes **standing up a thinking organization** a few clicks — and unlike money, organizations get smarter the longer they run.
