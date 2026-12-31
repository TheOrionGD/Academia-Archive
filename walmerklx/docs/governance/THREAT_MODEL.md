# Threat Model — Walmerklx

> **Document ID:** `GOV-TM-001`  
> **NIST AI RMF Alignment:** `MAP 2.1–2.3`, `MAP 4.1–4.2`, `MAP 5.1`, `MEASURE 2.4–2.7`  
> **Taxonomy Coverage:** STRIDE, OWASP Top 10 for Agentic Applications (`ASI01–ASI10`), MITRE ATLAS, NIST AI 600-1  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly

---

## 1. Scope & Threat Actors

| Threat Actor | Capability | Motivation |
| :--- | :--- | :--- |
| **External Unauthenticated Attacker** | Network probing, crafted API requests, malicious web/document inputs | Unauthorized access, RCE, data exfiltration, DoS |
| **Malicious / Compromised Tenant User** | Valid tenant bearer token, ability to submit prompts and invoke approved workflows | Cross-tenant data access, privilege escalation, budget exhaustion |
| **Indirect Prompt Injector (Untrusted Data)** | Embedded instructions inside PDFs, web pages, emails, RAG docs, or tool outputs | Agent goal hijack, secret exfiltration, unauthorized tool invocation |
| **Rogue / Compromised Subagent** | Valid workload identity (temporarily), compromised context or delegated capability | Lateral movement, confused deputy attacks, cascading loops |
| **Supply-Chain Adversary** | Compromised PyPI/npm dependency, container base image, or CI action | Backdoor injection, signing key theft, credential exfiltration |
| **Malicious Insider / Operator** | Console access or admin scope | Audit tampering, unauthorized irreversible action, secret theft |

---

## 2. Trust Boundaries

1. **TB-1 (Client ↔ Edge):** `walmerklx-console` (untrusted operator UI) → `walmerklx-gateway` (`:8100`).
2. **TB-2 (Edge ↔ Internal Mesh):** Authenticated gateway forwarding verified identity/tenant context to internal services.
3. **TB-3 (Agent ↔ Policy / Identity):** Orchestrator/workers requesting authorization decisions and capability verification.
4. **TB-4 (Agent ↔ Tool Execution):** `walmerklx-tool-gateway` (`:8104`) enforcing schemas, autonomy profiles, SSRF/FS/shell guards, WASM sandbox.
5. **TB-5 (Agent ↔ Model Provider):** `walmerklx-model-gateway` (`:8105`) enforcing DLP, guardrails, data classification, residency, quotas.
6. **TB-6 (Services ↔ Data & Audit Plane):** PostgreSQL RLS, WORM object storage, Redis, event bus, log sink.
7. **TB-7 (Build / CI ↔ Production Runtime):** GitHub Actions → container registry / signed Electron installer.

---

## 3. Threat Catalog (STRIDE + OWASP ASI01–ASI10)

| ID | Category | Threat Description | Trust Boundary | Likelihood | Impact | Inherent Risk | Mitigating Controls (Source-Implemented) | Residual Risk |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **TM-01** | `ASI01` / Tampering | **Direct & Indirect Prompt Injection / Goal Hijack** via user input, hidden HTML, delimiter spoofing, or documents | TB-1, TB-5 | High | Critical | **Critical** | 11-vector `PromptGuardrail` (`walmerklx-model-gateway/security/guardrails.py`), semantic isolation, policy authz independent of LLM output | Low–Medium |
| **TM-02** | `ASI02` / Elevation | **Tool Misuse, Shell Injection & SSRF** (e.g., `bash`, `curl 169.254.169.254`, path traversal `../`) | TB-4 | High | Critical | **Critical** | `BLOCKED_SHELL_TOOLS`, regex command-injection block, metadata/CGNAT/IPv6-mapped SSRF block, FS prefix check, typed I/O schemas, WASM sandbox | Low |
| **TM-03** | `ASI03` / Spoofing | **Identity Spoofing & Confused Deputy** (spoofed `X-Tenant-Id`, `X-Admin`, stolen capability replay) | TB-1, TB-2, TB-3 | Medium | Critical | **Critical** | Gateway strips untrusted headers; SPIFFE X.509/JWT-SVID (`exp <= 900s`); `holder_spiffe_id` + `audience` binding; replay nonce store; live revocation | Low |
| **TM-04** | `ASI04` / Supply Chain | **Dependency / Container / CI Compromise** | TB-7 | Medium | Critical | **Critical** | Lockfiles, `npm ci --ignore-scripts`, Gitleaks, CodeQL, Bandit, Semgrep, Trivy, Syft SBOMs, Cosign, SLSA v1.1 L3 provenance | Low–Medium |
| **TM-05** | `ASI05` / Tampering | **Unexpected Code Execution (RCE)** via agent tools or Electron renderer | TB-1, TB-4 | Medium | Critical | **Critical** | Wasmtime sandbox modules (`wasm_sandbox/`); Electron `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, strict CSP | Low |
| **TM-06** | `ASI06` / Tampering | **Memory & Context Poisoning** across turns or tenants | TB-3, TB-6 | Medium | High | **High** | Tenant-scoped sessions, PostgreSQL RLS (`app.current_tenant_id`), DIFC integrity lattice | Medium |
| **TM-07** | `ASI07` / Info Disclosure | **Insecure Inter-Agent Comm & Data Exfiltration** (system prompt leak, markdown image exfil, PII/secret leakage) | TB-3, TB-5 | High | High | **High** | 17-rule DLP scanner (prompt & response), markdown exfil vector block, `max_data_classification` model ceiling, ZDR/region rules | Low–Medium |
| **TM-08** | `ASI08` / DoS | **Cascading Failures, Runaway Loops & Cost Exhaustion** | TB-4, TB-5 | High | High | **High** | RPM/TPM/USD budgets, `max_calls`/`max_total_cost`, 3-state circuit breakers, tool timeouts, memory caps | Low |
| **TM-09** | `ASI09` / Repudiation | **Human-Agent Trust Exploitation / Unapproved Irreversible Action** | TB-1, TB-4 | Medium | Critical | **Critical** | Dual control (`policy_decision_id` + `human_approval_id`/`workflow_id`) for 18 `HIGH_RISK_CATEGORIES` & `DEFAULT_IRREVERSIBLE_ACTIONS`, idempotency keys | Low |
| **TM-10** | `ASI10` / Elevation | **Rogue Agent Drift & Byzantine Behavior** | TB-2, TB-3 | Medium | High | **High** | Bayesian trust scoring, semantic drift & entropy telemetry, SOAR quarantine, kill-switch on `walmerklx-admin-api` | Low–Medium |
| **TM-11** | Repudiation | **Audit Log Tampering / Deletion** | TB-6 | Low | Critical | **High** | PostgreSQL trigger blocking `UPDATE`/`DELETE` on `audit_events`, SHA3-256 DAG/Merkle batches, WORM object lock external anchors | Low |
| **TM-12** | Info Disclosure | **Cross-Tenant Data Leakage** in DB, cache, or tool resources | TB-2, TB-4, TB-6 | Medium | Critical | **Critical** | `enforce_tenant_boundary()`, PostgreSQL `FORCE ROW LEVEL SECURITY`, resource-prefix check (`tenant:<id>`) | Low |
| **TM-13** | Info Disclosure | **Model Confabulation / Unvalidated Output** causing downstream harm (medical/legal/financial) | TB-5 | High | High | **High** | `RECOMMENDATION` / `HUMAN_APPROVED_EXECUTION` autonomy caps on high-stakes swarms, JSON response schema validation, domain HITL sign-off | Medium |
| **TM-14** | Info Disclosure | **Mock LLM Fallback in Production** masking missing keys or fake safety behavior | TB-5 | Low | High | **Medium** | `is_mock_allowed_env()` + production startup fail-closed if `MOCK_LLM=1` | Low |

---

## 4. Open Threat Assumptions & Future Hardening

1. **Multi-Stage Semantic Attacks:** Regex-based prompt injection detectors (`guardrails.py`) are effective against known patterns but can be bypassed by novel paraphrasing or obfuscated multilingual payloads. Defense-in-depth therefore relies on **structured formal policy authorization**, **autonomy caps**, **DLP egress redaction**, and **HITL dual control** rather than guardrails alone.
2. **External Provider Trust:** Model providers (Google Gemini, Groq) operate outside Walmerklx's network perimeter; contractual DPA, ZDR, and training opt-out enforcement must be verified operationally.
3. **Production Deployment Dependency:** Threat mitigations for `TM-03`, `TM-04`, `TM-11`, and `TM-12` require live SPIRE, KMS, GitHub Rulesets, WORM Object Lock, and PostgreSQL RLS verification in staging/prod.
