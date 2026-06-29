# BACHU — Organization DNA

**Org DNA is the genome of an organization** — the heritable, mutable configuration that defines how an org thinks, decides, communicates, and evolves. It is the single most differentiating primitive in BACHU: it's why two orgs with identical rosters behave like different companies, and it's what *evolves* over time.

---

## 1. Why DNA Exists

A real company's behavior isn't just its org chart — it's its **culture and governance**: how much risk it takes, how it makes decisions, how it communicates, how rigorous it is, what it values. BACHU encodes that as structured, versioned data so it can be:

1. **Templated** — pick "Lean Startup" vs "Enterprise Rigor" vs "Research Lab" DNA at founding.
2. **Inherited** — every agent's behavior derives from it (no per-agent re-specification of values).
3. **Evolved** — outcomes tune it over time (the org's "personality" matures).
4. **Audited** — every behavioral trait is inspectable and every change is a versioned event.

## 2. DNA Schema

```jsonc
{
  "dna_id": "uuid",
  "org_id": "uuid",
  "version": 7,                       // bumped on every mutation (full history retained)
  "template": "lean-startup@1.0",     // provenance
  "traits": {
    "risk_tolerance": 0.7,            // 0 cautious … 1 bold; affects proposal boldness + escalation
    "decision_style": "chair_decides",// consensus | weighted_expertise | chair_decides | democratic | human_required
    "rigor": 0.6,                     // critique rounds, Critic strictness, review bounce sensitivity
    "speed_vs_quality": 0.65,         // 0 quality-max … 1 speed-max; affects budgets + early-stop
    "autonomy": 0.4,                  // 0 ask-often … 1 act-often; affects checkpoint density
    "transparency": 0.8,              // how much reasoning the org surfaces to the user
    "communication": {                // tone the org speaks in
      "formality": 0.5,
      "verbosity": 0.4,
      "candor": 0.8                   // how bluntly dissent is expressed
    },
    "innovation": 0.6,                // novelty-seeking vs proven-path bias
    "frugality": 0.5                  // cost discipline (interacts with model tiering)
  },
  "values": [                         // first-class principles agents must weigh
    "Bias to evidence over opinion",
    "Protect user trust above speed",
    "Disagree and commit"
  ],
  "voting_policy": "weighted_expertise",
  "checkpoint_policy": {              // which action classes force a human gate
    "external_comms": "always",
    "spend": "over:100usd",
    "data_delete": "always",
    "irreversible": "always"
  },
  "governance_traits": ["voting_policy", "checkpoint_policy", "values"],  // protected: human-approval to mutate
  "evolution": {
    "enabled": true,
    "aggressiveness": 0.3,            // step size of auto-mutations
    "max_delta_per_mission": 0.05,    // bounded change per trait per mission
    "auto_mutable": ["risk_tolerance","rigor","speed_vs_quality","communication","innovation","frugality"],
    "approval_required": ["decision_style","autonomy","voting_policy","checkpoint_policy","values"]
  }
}
```

## 3. How DNA Shapes Behavior (the wiring)

| Trait | Where it bites |
|---|---|
| `risk_tolerance` | Proposal boldness; when agents escalate; how aggressively plans are scoped |
| `decision_style` / `voting_policy` | Deliberation tallying + tiebreak ladder (`ORCHESTRATOR.md` §7) |
| `rigor` | Number of critique rounds; Critic strictness; review bounce threshold |
| `speed_vs_quality` | Turn/cost budgets; early-stop thresholds; model tiering bias |
| `autonomy` | Checkpoint density (more autonomy = fewer gates, within safety floor) |
| `transparency` | How much reasoning is streamed/displayed to the user |
| `communication.*` | The `voice`/tone layer of every agent prompt |
| `frugality` | Model-tier selection bias; deliberation budget caps |
| `values` | Injected into every agent's preamble; weighed in deliberation and synthesis |

DNA is compiled into prompt layers (`AI_ENGINE.md` §4) and scheduler policies (`ORCHESTRATOR.md`). One change propagates org-wide on the next mission.

## 4. Safety Floor (non-negotiable)

Some governance is **not** subject to DNA's autonomy dial:
- Irreversible actions (`data_delete`, external financial actions) **always** gate to a human regardless of `autonomy`.
- `governance_traits` (`voting_policy`, `checkpoint_policy`, `values`, `decision_style`, `autonomy`) require **explicit human approval** to mutate — evolution can *propose* but not silently apply.
- A global org **kill switch** is always available.

**Why:** evolution must never be able to quietly make an org reckless. The dangerous traits are exactly the ones we lock behind human approval.

## 5. DNA Templates (founding presets)

| Template | Personality | Defaults |
|---|---|---|
| **Lean Startup** | Fast, bold, scrappy | high risk, high speed, low rigor, high autonomy, frugal |
| **Enterprise Rigor** | Careful, auditable, consensus | low risk, high rigor, consensus/weighted voting, dense checkpoints |
| **Research Lab** | Curious, evidence-obsessed | high innovation, max rigor on claims, low frugality (explores), high transparency |
| **Creative Studio** | Divergent, expressive | high innovation, candid comms, moderate rigor |
| **Ops Machine** | Reliable, procedural | low risk, high frugality, playbook-driven, low verbosity |

Templates are the **fast on-ramp** for the demo and for new users — "found a company in one click." They're forkable and editable.

## 6. The Evolution Mechanism

After each mission, the Reflection step (`AI_ENGINE.md` §9) proposes **DNA deltas** grounded in measured outcomes:

```
signal                              → proposed delta
review bounced N times              → rigor +δ (auto, bounded)
mission slow, quality high          → speed_vs_quality +δ if user valued speed (auto)
deliberation never changed outcome  → suppress debate for this class (policy, not trait)
human overrode a decision class     → checkpoint_policy tighten (PROPOSE → human approval)
cost over budget repeatedly         → frugality +δ; tier bias down (auto)
user praised a bold call            → risk_tolerance +δ (auto, bounded)
```

**Rules:**
- **Bounded & small-step:** `max_delta_per_mission` caps change; no whiplash.
- **Reversible:** every version retained; one-click rollback.
- **Explainable:** each delta carries a rationale + the events that justified it (shown in the DNA changelog UI).
- **Gated for governance:** protected traits need human sign-off.

**Why bounded/reversible/explainable:** an evolving system that mutates fast, opaquely, or irreversibly is a liability, not a feature. The magic must stay legible and safe.

## 7. DNA Versioning & Audit

- DNA is **event-sourced** like everything else: `DnaInitialized`, `DnaDeltaProposed`, `DnaDeltaApplied`, `DnaRolledBack`.
- The UI exposes a **DNA changelog**: what changed, when, why, and the outcomes that drove it — a literal "personality history" of the organization.
- Diffing two DNA versions explains behavioral shifts between missions.

## 8. Heredity (forking & lineage)

- **Fork an org** → child inherits parent DNA (and optionally memory). Lineage is tracked (`forked_from`).
- This enables: A/B-ing two cultures on the same mission, spinning a "subsidiary" with a tweaked genome, or selling a proven org blueprint on the marketplace.
- **Why "heritable" matters:** it turns a great organization into a *reproducible asset* — the core of the future marketplace and a genuine network effect.

## 9. Trade-offs & Alternatives

- **Alternative considered:** bake behavior into per-agent prompts. **Rejected** — unmaintainable, inconsistent, can't evolve org-wide, not auditable.
- **Alternative considered:** free-text "culture description." **Rejected** — not machine-actionable; can't tune, diff, or bound mutation. Structured traits + a `values` free-text field gives both rigor and expressiveness.
- **Trade-off of structured DNA:** designing the trait set well is hard and somewhat opinionated. **Mitigation:** start with a small, high-leverage trait set (above), expand empirically, keep it versioned so changes to the *schema* are themselves tracked.

## 10. Open Questions (`DECISIONS.md`)

- Optimal default `aggressiveness` for evolution (bias low).
- Should `values` ever auto-evolve, or always human-curated? (Default: human-curated.)
- Cross-org "cultural learnings" (privacy-safe distillation) — later, opt-in only.
