# AI System Inventory — Walmerklx

> **Document ID:** `GOV-INV-SYS-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.6`, `MAP 1.1–1.6`  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly

---

## 1. Platform-Level AI Systems & Subsystems

| System ID | System / Service | Role & Purpose | Port (Prod / Dev) | Trust Zone | AI/GenAI Component? | Data Classification Max | Owner Role | Lifecycle Status |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- | :--- |
| `SYS-001` | `walmerklx-gateway` | Edge API gateway, auth verification, header sanitization, rate limiting, circuit breaker | `:8100` / `:8002` | Edge (DMZ) | No (Enforcement) | `RESTRICTED` | Platform Engineering Lead | Source-implemented |
| `SYS-002` | `walmerklx-identity` | SPIFFE/SPIRE identity, DID resolution, capability issuance/delegation/revocation | `:8101` / `:8002` | Security Mesh | No (Identity) | `RESTRICTED` | Platform Engineering Lead | Source-implemented |
| `SYS-003` | `walmerklx-policy` | Formal default-deny authorization, OPA/DIFC lattice, risk model, policy simulation/rollback | `:8102` / `:8002` | Security Mesh | Yes (AI Guardrail) | `RESTRICTED` | Security Lead / CISO | Source-implemented |
| `SYS-004` | `walmerklx-agent-orchestrator` | Multi-agent swarm registry & workflow dispatch (8 swarms, 80 subagents) | `:8103` / `:8000` | Compute | **Yes (Agentic AI)** | `RESTRICTED` | AI Platform Lead | Source-implemented |
| `SYS-005` | `walmerklx-tool-gateway` | MCP boundary, autonomy profiles, schema/SSRF/FS/shell guards, WASM sandbox, dual control | `:8104` / `:8002` | Execution | Yes (AI Guardrail) | `RESTRICTED` | Platform Engineering Lead | Source-implemented |
| `SYS-006` | `walmerklx-model-gateway` | LLM allowlist, DLP scanning, prompt-injection guardrails, quotas, budgets, fallback, eval promotion | `:8105` / — | Execution | **Yes (LLM Gateway)** | `CONFIDENTIAL` (egress cap) | AI Platform Lead | Source-implemented |
| `SYS-007` | `walmerklx-audit` | Append-only SHA3-256 DAG & Merkle provenance ledger with WORM external anchoring | `:8106` / `:8002` | Security Mesh | Yes (AI Provenance) | `RESTRICTED` | Security Lead / CISO | Source-implemented |
| `SYS-008` | `walmerklx-telemetry` | OTel ingestion, SIEM, Bayesian trust scoring, swarm baselines, SLO evaluation | `:8107` / `:8002` | Observability | Yes (Behavioral ML) | `INTERNAL` (redacted) | SRE / On-Call Lead | Source-implemented |
| `SYS-009` | `walmerklx-admin-api` | Privileged control plane, SOAR quarantine/release, policy updates, kill-switch | `:8108` / `:8002` | Control Plane | No (Control Plane) | `RESTRICTED` | Security Lead / CISO | Source-implemented |
| `SYS-010` | `walmerklx-console` | Electron + React operator console (`NOT` a security boundary) | `:8109` / `:5173` | Client | No (UI Only) | `INTERNAL` (display) | Frontend Lead | Source-implemented |

---

## 2. Domain AI Swarms Summary (Cross-Reference)

All 8 registered domain AI swarms run inside `walmerklx-agent-orchestrator` (`SYS-004`) and are cataloged in full in [AGENT_INVENTORY.md](AGENT_INVENTORY.md):

| Swarm ID | Agent Name | Domain | Subagents | Autonomy Level | Risk Tier (EU AI Act / Internal) |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `AG-001` | `trifecta_agent` | Education / Tutoring | 10 | `DRAFT_ONLY` | Low–Medium |
| `AG-002` | `finance_agent` | Financial Advisory & AML | 10 | `HUMAN_APPROVED_EXECUTION` | **High / Critical** |
| `AG-003` | `medical_agent` | Clinical Triage & Decision Support | 10 | `RECOMMENDATION` | **High / Critical** |
| `AG-004` | `cyber_defense_agent` | SecOps / SIEM / Containment | 10 | `BOUNDED_AUTOMATIC_EXECUTION` | High |
| `AG-005` | `devsecops_agent` | CI/CD Security & Release Gate | 10 | `HUMAN_APPROVED_EXECUTION` | High |
| `AG-006` | `legal_agent` | Contract Review & Regulatory Compliance | 10 | `RECOMMENDATION` | **High / Critical** |
| `AG-007` | `ecommerce_agent` | Supply Chain, Pricing & Fulfillment | 10 | `BOUNDED_AUTOMATIC_EXECUTION` | Medium |
| `AG-008` | `smart_city_agent` | Grid, Traffic, Transit & Emergency Routing | 10 | `HUMAN_APPROVED_EXECUTION` | **High / Critical** |

---

## 3. Out-of-Scope / Development-Only Components

- **Legacy / Local Dev Entrypoints:** `ADK Playground (:8000)` and `Zero-Trust Mesh (:8002)` are development topologies superseded by the 10-service production topology (`SYS-001`–`SYS-010`).
- **Mock LLM Provider (`DevOnlyMockProvider`):** Test/dev only; strictly blocked in staging and production.
- **Attack Runner & Benchmark Harness:** `walmerklx-agent-orchestrator/attacks/` and `experiments/benchmark.py` are non-production evaluation tools.
