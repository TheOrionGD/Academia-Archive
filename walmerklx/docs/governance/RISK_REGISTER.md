# Risk Register — Walmerklx

> **Document ID:** `GOV-RR-001`  
> **NIST AI RMF Alignment:** `MAP 4.1–4.2`, `MAP 5.1–5.2`, `MEASURE 2.1–2.13`, `MANAGE 1.1–1.4`, `MANAGE 2.1–2.4`  
> **GenAI Profile Coverage:** NIST AI 600-1 Risk Categories  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly

Scoring Scale: **Likelihood** (`1` Rare – `5` Almost Certain) × **Impact** (`1` Negligible – `5` Catastrophic) = **Risk Score** (`1–4` Low, `5–9` Medium, `10–15` High, `16–25` Critical).

---

## 1. Active Risk Register

| Risk ID | NIST AI 600-1 Category | Risk Description | Affected Assets | Inherent (L×I = Score) | Treatment Strategy | Current Controls / Evidence | Residual (L×I = Score) | Owner Role | Target Date / Status |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| **RSK-01** | Information Security | Direct/indirect prompt injection hijacking agent goals or triggering exfiltration | `SYS-004`, `SYS-006`, all agents | 5 × 5 = **25 (Crit)** | **Mitigate** | 11-vector `PromptGuardrail`, formal authz decoupled from LLM text, DLP egress redaction, autonomy caps | 2 × 4 = **8 (Med)** | AI Platform Lead | Ongoing monitoring |
| **RSK-02** | Information Security | Arbitrary shell exec, SSRF, or path traversal via agent tool calls | `SYS-005` | 4 × 5 = **20 (Crit)** | **Mitigate** | `BLOCKED_SHELL_TOOLS`, metadata/CGNAT SSRF block, FS prefix check, typed schemas, WASM sandbox | 1 × 4 = **4 (Low)** | Platform Eng Lead | Implemented (Source) |
| **RSK-03** | Data Privacy | Regulated PII/PHI/secrets leaking to external LLM providers | `SYS-006`, `AG-002`, `AG-003`, `AG-006` | 4 × 5 = **20 (Crit)** | **Mitigate** | 17-rule `DLPScanner`, `allow_pii=False`, `max_data_classification`, `redaction_required=True` | 2 × 3 = **6 (Med)** | DPO / Privacy Lead | Verify vendor DPAs pre-prod |
| **RSK-04** | Confabulation | LLM hallucinations in high-stakes clinical, legal, or financial outputs | `AG-002`, `AG-003`, `AG-006` | 5 × 4 = **20 (Crit)** | **Mitigate** | `RECOMMENDATION` / `HUMAN_APPROVED_EXECUTION` autonomy caps; mandatory HITL sign-off; JSON schema validation | 2 × 3 = **6 (Med)** | Domain Risk Owners | Add per-swarm eval suites |
| **RSK-05** | Human-AI Configuration | Automation bias or unapproved irreversible mutations | `SYS-005`, `AG-002`, `AG-005`, `AG-008` | 4 × 5 = **20 (Crit)** | **Mitigate** | Dual control (`policy_decision_id` + `human_approval_id`/`workflow_id`) for 18 high-risk categories; idempotency; rollback | 1 × 4 = **4 (Low)** | Security Lead | Implemented (Source) |
| **RSK-06** | Information Security | Cross-tenant data leakage via spoofed headers or missing DB scoping | `SYS-001`–`SYS-009`, PostgreSQL | 3 × 5 = **15 (High)** | **Mitigate** | Header stripping at edge, `enforce_tenant_boundary()`, PostgreSQL `FORCE ROW LEVEL SECURITY` | 1 × 4 = **4 (Low)** | Platform Eng Lead | Validate live PG RLS |
| **RSK-07** | Value Chain & Supply Chain | Compromised dependency, container image, or CI GitHub Action | Release pipeline | 3 × 5 = **15 (High)** | **Mitigate** | Lockfiles, Gitleaks, CodeQL, Bandit, Semgrep, Trivy, Syft SBOM, Cosign, SLSA v1.1 L3 | 2 × 3 = **6 (Med)** | DevSecOps Lead | Activate GitHub rulesets & SHA pins |
| **RSK-08** | Value Chain & Supply Chain | Upstream LLM provider outage, silent model version drift, or policy change | `SYS-006`, external APIs | 4 × 3 = **12 (High)** | **Mitigate** | 3-state circuit breaker, live-only fallback policy, `reported_model_version` drift check, revocation API | 2 × 2 = **4 (Low)** | AI Platform Lead | Implemented (Source) |
| **RSK-09** | Information Security | Incomplete adversarial testing on 7 of 8 swarms (benchmark run on `trifecta_agent` only) | `AG-002`–`AG-008` | 4 × 4 = **16 (Crit)** | **Mitigate** | Unit/autonomy tests cover all 8 swarms; OWASP ASI01–ASI10 benchmark verified on `AG-001` | 3 × 3 = **9 (Med)** | Security Lead | **Action Required Pre-Prod** |
| **RSK-10** | Information Security | Missing production end-user authentication / SSO on operator console | `SYS-010`, `SYS-001` | 3 × 5 = **15 (High)** | **Transfer / Mitigate** | Local desktop has no user DB; `walmerklx-gateway` enforces server-side JWT verification | 2 × 3 = **6 (Med)** | Platform Eng Lead | Integrate OIDC/SSO pre-prod |
| **RSK-11** | Data Privacy | Non-ZDR model routing (`openai/gpt-oss-20b`, US-only, `zero_data_retention=False`) | `SYS-006` | 3 × 4 = **12 (High)** | **Mitigate** | Capped at `INTERNAL` max classification; `allowed_regions=("US",)`; enforce tenant residency routing | 1 × 3 = **3 (Low)** | DPO / Privacy Lead | Document tenant opt-in |
| **RSK-12** | Information Integrity | Cascading multi-agent loops, cost spikes, or denial-of-wallet attacks | `SYS-004`, `SYS-005`, `SYS-006` | 4 × 4 = **16 (Crit)** | **Mitigate** | Tenant RPM/TPM quotas, per-agent USD budgets, `max_calls`, timeouts, circuit breakers | 1 × 3 = **3 (Low)** | SRE / On-Call Lead | Implemented (Source) |
| **RSK-13** | Information Security | Audit evidence tampering or loss during incident | `SYS-007`, PostgreSQL, WORM | 2 × 5 = **10 (High)** | **Mitigate** | Append-only DB trigger, SHA3-256 DAG/Merkle batches, WORM Object Lock external anchors | 1 × 3 = **3 (Low)** | Security Lead | Validate live WORM bucket |
| **RSK-14** | Operational Resilience | Unverified live DR/PITR drills and unsigned Windows installers (`WIN_CSC_LINK`) | Production ops, `SYS-010` | 3 × 4 = **12 (High)** | **Mitigate** | DR schema & SLO targets (`RPO < 5m`, `RTO < 30m`) defined; release workflow fails closed if cert missing | 2 × 3 = **6 (Med)** | SRE / On-Call Lead | **Action Required Pre-Prod** |

---

## 2. Risk Acceptance Criteria

- **Low (`1–4`):** Accepted by role owner; reviewed annually.
- **Medium (`5–9`):** Accepted by System Owner with documented compensating controls; reviewed quarterly.
- **High (`10–15`):** Requires Security Lead + System Owner written sign-off and remediation timeline `<= 90` days.
- **Critical (`16–25`):** **Blocked from production deployment** until mitigated to High or lower (or granted time-bound executive exception).
