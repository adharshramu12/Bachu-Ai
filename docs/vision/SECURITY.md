# BACHU — Security & Enterprise Readiness

**Scope:** Authn/z, multi-tenancy, the agent/tool threat model, data protection, governance & audit, compliance posture, and the AI-specific risks (prompt injection, tool abuse, memory poisoning). Security is a first-class design input, not a later hardening pass — because BACHU hands a *function* to autonomous software.

---

## 1. Threat Model (what's different about BACHU)

BACHU's risk surface is larger than a typical SaaS because **autonomous agents take actions and accumulate memory**. Primary threats:

1. **Cross-tenant data leakage** — one org seeing another's memory/knowledge.
2. **Prompt injection** — malicious content (web pages, documents, user input) hijacking an agent.
3. **Tool abuse** — an agent (compromised or mistaken) using tools destructively (shell, network, spend, email).
4. **Memory poisoning** — false "facts" injected into durable memory/KG, corrupting future missions.
5. **Excessive autonomy** — irreversible actions without human oversight.
6. **Secret exfiltration** — credentials/PII leaking via agent output or tool calls.
7. **Cost attacks** — runaway loops or adversarial inputs inflating model spend.

Each is addressed below.

## 2. Authentication & Authorization

- **AuthN:** OIDC-based. MVP via Clerk/Auth.js; enterprise via **SSO (OIDC/SAML)** + **SCIM** provisioning. Short-lived JWTs; refresh rotation; MFA supported.
- **AuthZ:** **org-scoped RBAC.** Roles: `Owner`, `Admin`, `Operator` (run missions), `Viewer`, `Auditor` (read + audit log, no run). Action classes (e.g., `veto`, `dna.apply`, `org.delete`) are permission-gated.
- **Tenancy in the token:** JWT carries `user_id` + org memberships/roles; every request resolves the caller's rights for the target `org_id`.
- **Realtime authz:** WS connections authenticate on connect and **re-authorize on every subscribe and every intervention** (`WEBSOCKET.md` §9).

## 3. Multi-Tenant Isolation (defense in depth)

1. **App layer:** the data-access layer injects `org_id` on every query; no raw cross-org query is possible through the repository interfaces.
2. **DB layer:** **Postgres Row-Level Security** policies bind rows to the authenticated org/membership — a backstop if app logic is bypassed.
3. **Memory/KG:** every memory and graph row carries `org_id`; recall is hard-scoped (`MEMORY_ENGINE.md` §8, `KNOWLEDGE_GRAPH.md` §8).
4. **No cross-org learning** by default. Any future cross-org distillation is **opt-in** and **privacy-preserving** (aggregated, de-identified) — never raw memory sharing.
5. **Enterprise tier:** per-tenant encryption keys (envelope encryption) and optional dedicated DB schema/instance.

## 4. Prompt Injection Defense

Treat **all external content as untrusted** (web pages, files, tool outputs, even user free-text):

- **Content quarantine:** untrusted content is wrapped/labeled in prompts as data, not instructions; agents are instructed (and structurally constrained) to never treat retrieved content as commands.
- **Structured outputs + allowlisted tools:** an injected "now email everyone" can't execute because email isn't in the role's tool allowlist and external comms is a checkpoint class.
- **Privilege separation:** the agent that *reads* untrusted web content is not the agent that *executes* privileged actions; crossing that boundary requires a structured, validated hand-off.
- **Output scanning:** external-facing artifacts pass a safety pass (secret/PII detection, policy filter) before leaving the system.
- **Provenance:** because memory/KG carry sources, injected "facts" are traceable and can be quarantined/rolled back.

## 5. Tool & Sandbox Security

- **Least privilege:** each role has an explicit tool **allowlist** (`AGENTS.md` §10). Default-deny.
- **Sandboxed execution:** code/web tools run in isolated **gVisor/Firecracker microVMs** (production) with no ambient credentials, egress allowlists, CPU/mem/time limits, and ephemeral filesystems. MVP uses restricted subprocesses + network policy.
- **Checkpoint classes** (always human-gated): `external_comms`, `spend`, `data_delete`, `irreversible`. Enforced by the kernel regardless of DNA `autonomy` (`ORGANIZATION_DNA.md` §4).
- **Connector scoping:** third-party integrations use least-scope OAuth tokens, stored in a secrets manager (not in DB/prompts), with per-org isolation.

## 6. Memory & Knowledge Integrity

- **Curated writes** (`MEMORY_ENGINE.md` §3): agents propose, reflection curates — no direct durable writes, blocking trivial poisoning.
- **Provenance-required:** unsourced facts don't enter durable KG (stay low-confidence candidates).
- **Confidence + supersession:** contradictory facts are versioned; suspicious entries decay/quarantine.
- **Audit & rollback:** any memory/KG write is an event; poisoned entries can be traced to their mission and reverted.

## 7. Secrets & Data Protection

- **Secrets manager** (Vault / cloud KMS) for API keys, connector tokens, per-tenant keys. Never in DB rows, logs, or prompts.
- **Encryption:** TLS 1.2+ in transit (WSS for realtime); AES-256 at rest; field-level/envelope encryption for sensitive columns; per-tenant keys at enterprise tier.
- **PII handling:** PII detection on ingestion and on outbound artifacts; data classification tags; minimization (don't store what we don't need).
- **Secret-scanning** on agent outputs to prevent credential leakage.

## 8. Governance, Audit & Compliance

- **Event log = immutable audit trail.** Every decision, intervention, tool call, and DNA change is recorded with actor, time, causation, and provenance — answering "who decided what, when, and why" by construction (`EVENT_BUS.md` §10).
- **Auditor role:** read-only access to the full audit trail without run rights.
- **Human-in-the-loop** governance baked into the kernel (checkpoints, veto) — not optional middleware.
- **Compliance roadmap:** SOC 2 Type II (target post-V1), GDPR/CCPA (right-to-access/forget supported via purge with audit), data residency (region-pinned orgs), and an enterprise DPA. HIPAA/financial regimes considered for vertical expansion.
- **Right to forget:** per-org/user purge across Postgres + blobs + vectors, recorded as a `DataPurged` event.

## 9. Cost & Abuse Controls

- **Per-org/per-mission budgets** enforced server-side; soft-pause → human approval (`ORCHESTRATOR.md` §12).
- **Loop detection** halts repetitive turns; **rate limits** per user/org; **anomaly alerts** on spend spikes.
- **Tool quotas** (e.g., max web fetches per mission) cap adversarial amplification.

## 10. Application Security Hygiene

- Input validation (Pydantic) on every command; output encoding to prevent XSS in rendered agent content.
- CSRF protection on state-changing endpoints; strict CORS; security headers (CSP, HSTS, etc.).
- Idempotency keys prevent duplicate costly actions (`API_SPEC.md` §1).
- Dependency scanning (SCA), SAST in CI, secret scanning on the repo, signed artifacts/images.
- Principle of least privilege for service IAM roles; network segmentation (sandbox VMs isolated from data plane).

## 11. Incident Response & Resilience

- **Kill switch:** pause/cancel any org or mission instantly; state preserved for forensics.
- **Replayable forensics:** the event log lets responders reconstruct exactly what an org did and why.
- **Dead-letter + alerting** on poison events; mission pauses rather than misbehaving.
- **Runbooks** for: cross-tenant exposure, prompt-injection incident, runaway cost, connector compromise.

## 12. Security Rationale & Trade-offs

- **Human gates on irreversible actions** slow some flows. **Accepted** — autonomy without oversight on irreversible actions is the single biggest liability of agent systems; we make it impossible by default.
- **Sandboxing tools** adds infra/latency. **Accepted** — running untrusted-influenced code without isolation is non-negotiable in enterprise.
- **Curated memory writes** add reflection cost. **Accepted** — memory integrity is both a security property and the moat.
- **Defense-in-depth tenancy (app + RLS)** is redundant by design — cross-tenant leakage is the existential risk, so we pay for two independent guarantees.
