# System Security Plan (SSP) — Walmerklx

> **Document ID:** `GOV-SSP-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.1–1.7`, `MAP 1.1–1.6`, `MANAGE 2.1–2.4`, `MANAGE 4.1–4.3`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Annual  
> **System Owner:** Repository Maintainer (`@TheOrionGD`) / Production System Owner (TBD at deployment)

---

## 1. System Identification & Purpose

| Attribute | Value |
| :--- | :--- |
| **System Name** | Walmerklx Zero-Trust Multi-Agent Security Platform |
| **System Type** | AI Agent Security Mesh, Multi-Agent Orchestrator, Model/Tool Gateways, Operator Console |
| **Current Topology (Local Dev)** | `ADK Playground (:8000)`, `Zero-Trust Mesh (:8002)`, `Electron/Vite Console (:5173)` |
| **Target Topology (Production)** | 10 independently deployable services (`:8100`–`:8109`) + Data/Observability Plane |
| **Deployment Environments** | Development (`dev.walmerklx.internal`), Staging (`staging.walmerklx.internal`), Production (`prod.walmerklx.internal`) |
| **Supported Runtimes** | Python `3.11–3.13` (recommended `3.12`), Node.js `22 / 24 / 26` (recommended `22`) |
| **Data Classification Ceiling** | `RESTRICTED` (server-side; external LLM egress strictly capped per model policy — see [MODEL_INVENTORY.md](MODEL_INVENTORY.md)) |

---

## 2. Authorization Boundary & Core Security Invariant

- **Included in Boundary:** `walmerklx-gateway` (`:8100`), `walmerklx-identity` (`:8101`), `walmerklx-policy` (`:8102`), `walmerklx-agent-orchestrator` (`:8103`), `walmerklx-tool-gateway` (`:8104`), `walmerklx-model-gateway` (`:8105`), `walmerklx-audit` (`:8106`), `walmerklx-telemetry` (`:8107`), `walmerklx-admin-api` (`:8108`), supporting datastores (PostgreSQL, WORM object storage, Redis, event bus, log sink), and SPIRE workload identity infrastructure.
- **Excluded from Security Trust Boundary:** `walmerklx-console` (`:8109`, Electron/React operator UI). It holds **no** private keys, CA certs, LLM API keys, DB credentials, or signing secrets, and makes **no** authoritative policy decisions.
- **External Dependencies (Out of Direct Control):** Live LLM provider APIs (Google Gemini, Groq), Cloud KMS/HSM provider (`aws-kms`, `gcp-kms`, `azure-keyvault`, or `pkcs11-hsm`), external SIEM/log sink, container registry (`ghcr.io`), and GitHub Actions CI runners.

---

## 3. Baseline Security Controls

### 3.1 Identity, Authentication & Access Control
| Control | Implementation | Evidence / Path | Status |
| :--- | :--- | :--- | :---: |
| **Edge Authentication & Header Sanitization** | Strips `X-Tenant-Id`, `X-User-Id`, `X-User-Role`, `X-User-Scopes`, `X-Admin`, `X-Walmerklx-Verified`; verifies JWT/Bearer server-side; fails closed with `401` | `walmerklx-gateway/`, `walmerklx_platform/common/auth.py` | Implemented (Source) |
| **Workload Identity (SPIFFE/SPIRE)** | Isolated trust domains; X.509-SVID (`15m` prod TTL) & JWT-SVID (`5m` prod TTL, `exp <= 900s`); automatic rotation at `75%` TTL | `walmerklx_platform/common/workload_identity.py`, `deploy/spire/prod-server.conf` | Implemented (Source); SPIRE Cluster Operational |
| **No Private Keys in Containers** | `assert_no_container_private_keys()` blocks `.key`, `_key.pem`, `private.pem`, `.p12`, `.pfx` in production | `walmerklx_platform/common/workload_identity.py` | Implemented (Source) |
| **Cloud KMS / HSM Signing** | `WALMERKLX_KMS_PROVIDER` + `WALMERKLX_KMS_KEY_ID` required in production; `EphemeralDevSigner` blocked | `walmerklx_platform/common/workload_identity.py` | Implemented (Source); KMS Operational |
| **Formal Zero-Trust Authorization** | Default-deny `PolicyBundle`; 9 canonical `audit_answers`; no regex-based authz; tenant isolation (`403`) | `walmerklx-policy/opaf/authorization_engine.py` | Implemented (Source) |
| **Capabilities & Delegation** | Time-limited, audience-bound, non-transferable `PolicyCapability` with max delegation depth `2` and live revocation | `walmerklx-policy/opaf/authorization_engine.py`, `walmerklx-identity/` | Implemented (Source) |
| **Admin RBAC Separation** | `walmerklx-admin-api` (`:8108`) requires server-verified `admin` scope | `walmerklx-admin-api/` | Implemented (Source) |

### 3.2 AI / GenAI Specific Controls (Agentic & LLM Plane)
| Control | Implementation | Evidence / Path | Status |
| :--- | :--- | :--- | :---: |
| **Model Allowlist & Mock Block** | Only promoted, non-revoked models allowed; `DevOnlyMockProvider` blocked in staging/production | `walmerklx-model-gateway/gateway_engine.py` | Implemented (Source) |
| **DLP Scanning & Redaction** | 17 regex/Luhn/entropy rules for secrets & PII on both prompt and response; raw secrets stripped from audit | `walmerklx-model-gateway/security/dlp.py` | Implemented (Source) |
| **Prompt Injection Guardrails** | 11 adversarial vector detectors (override, jailbreak, extraction, markdown exfil, HTML injection, delimiter spoof, env dump, etc.) | `walmerklx-model-gateway/security/guardrails.py` | Implemented (Source) |
| **Quotas, Budgets & Replay Guard** | Tenant RPM/TPM quotas, per-agent USD budgets, TTL-bounded nonce store, timestamp freshness | `walmerklx-model-gateway/gateway_engine.py` | Implemented (Source) |
| **Autonomy Profiles & Tool Sandboxing** | 6 autonomy levels, typed I/O schemas, shell/SSRF/FS traversal blocks, idempotency, dry-run, compensating actions, WASM sandbox | `walmerklx-tool-gateway/autonomy_control.py`, `wasm_sandbox/` | Implemented (Source) |
| **Dual-Control HITL** | Policy decision + human approval (or pre-approved workflow) for 18 `HIGH_RISK_CATEGORIES` and `DEFAULT_IRREVERSIBLE_ACTIONS` | `walmerklx-tool-gateway/autonomy_control.py`, `walmerklx-policy/opaf/authorization_engine.py` | Implemented (Source) |

### 3.3 Data Protection, Persistence & Cryptography
| Control | Implementation | Evidence / Path | Status |
| :--- | :--- | :--- | :---: |
| **Production Datastore Validation** | Startup fails closed if SQLite, plaintext transport, or missing durability controls are configured in prod | `walmerklx_platform/common/data_architecture.py` | Implemented (Source) |
| **Row-Level Security (RLS)** | `ENABLE/FORCE ROW LEVEL SECURITY` scoped by `app.current_tenant_id` on tenant-scoped PostgreSQL tables | `walmerklx_platform/data/migrations/001_initial_schema.sql`, `002_backup_dr_and_lifecycle.sql` | Implemented (Source) |
| **Encryption In Transit & At Rest** | TLS enforced for PG (`sslmode=require\|verify-ca\|verify-full`), Redis (`rediss://`), Object Lock (`https://`), event bus (mTLS), KMS at rest | `docs/PRODUCTION_DATA_ARCHITECTURE.md` | Implemented (Config); KMS Operational |
| **Immutable Audit & WORM Anchoring** | Append-only `audit_events` trigger blocking `UPDATE`/`DELETE`, SHA3-256 DAG/Merkle batches, WORM object lock | `walmerklx-audit/audit/storage.py` | Implemented (Source) |

### 3.4 Network Segmentation, Client Security & Observability
| Control | Implementation | Evidence / Path | Status |
| :--- | :--- | :--- | :---: |
| **Kubernetes Zero-Trust NetworkPolicy** | Default-deny ingress & egress; only `walmerklx-gateway` exposed externally | `deploy/k8s/network-policies.yaml` | Implemented (Manifest) |
| **Electron Hardening** | `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, `webSecurity: true`, strict CSP, typed IPC | `walmerklx-console/`, `rules.json` | Implemented (Source) |
| **Standardized Observability** | OpenTelemetry traces/metrics/JSON logs (`v1.0`), W3C `traceparent`, automatic secret & raw prompt redaction | `walmerklx_platform/common/observability.py`, `deploy/otel/otel-collector-config.yaml` | Implemented (Source) |
| **Supply Chain Security (SLSA v1.1 L3)** | Lockfiles, Gitleaks, CodeQL, Bandit, Semgrep, ZAP DAST, Trivy, Syft SBOMs, Cosign, `actions/attest-build-provenance`, exception gate | `.github/workflows/`, `docs/SUPPLY_CHAIN_SECURITY.md` | Implemented (Workflows); GitHub Settings Operational |

---

## 4. Production Fail-Closed Startup Requirements

Per [`config/production.env.example`](../../config/production.env.example) and `walmerklx_platform/common/walmerklx_env.py`, production services refuse to start if:
1. `MOCK_LLM=1` or `INTEGRATION_TEST=TRUE`.
2. Wildcard CORS (`*`) or `localhost` URLs are configured.
3. Live LLM API key is missing (for `walmerklx-model-gateway`).
4. SPIFFE is disabled or unreachable, or `dev`/`staging` trust domain is used.
5. Long-lived private keys exist inside container secret paths.
6. SQLite or unencrypted datastore connections are configured.

---

## 5. Known Gaps & Operational Prerequisites

1. **Named User Authentication:** The local desktop console does not implement end-user login or an account DB; production deployments must front `walmerklx-gateway` with an OIDC/SSO identity provider.
2. **GitHub Platform Activation:** Protected branch rulesets (`.github/RULESET.json`), secret scanning push protection, SHA-pinned Action commits, and Windows Authenticode secrets (`WIN_CSC_LINK`) must be configured on the remote GitHub repository.
3. **External Infrastructure Validation:** Live PostgreSQL HA/PITR, WORM object storage buckets, SPIRE servers, KMS/HSM keys, and event bus clusters require runtime verification prior to production ATO (Authority to Operate).
4. **Formal Support Matrix:** No external SLA or supported release lifecycle table is currently published.
