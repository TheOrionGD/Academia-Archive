# Release Security Checklist — Walmerklx

> **Document ID:** `GOV-RSC-001`  
> **NIST AI RMF Alignment:** `MEASURE 2.1–2.7`, `MANAGE 2.1–2.4`, `MANAGE 3.1–3.2`  
> **Standards:** SLSA v1.1 Build Level 3, OpenSSF Scorecard, OWASP ASVS 5.0  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Cadence:** Execute on **every** SemVer release tag

---

## 1. Pre-Release Source & Branch Gates

- [ ] Release version synchronized across `VERSION`, `package.json`, `walmerklx-console/package.json` (or `app/package.json`), and `walmerklx-agent-orchestrator/pyproject.toml`.
- [ ] All changes merged via protected branch with **2 approvals**, CODEOWNERS review, linear history, and verified commit signatures (`.github/RULESET.json`).
- [ ] All unit, contract, and security tests pass (`npm test`, `npm run lint`, `npm run test:python`, `pytest walmerklx_platform/tests/`).
- [ ] Zero unresolved mock data, fake responses, or dev bypasses in production code (`rules.json`).

---

## 2. Static, Secret, License & Dynamic Security Scans

- [ ] **Secret Scanning (Gitleaks):** Passed (`.gitleaks.toml`, `.github/workflows/ci-security.yml`).
- [ ] **SAST:** CodeQL (Python + JS/TS), Bandit (Python), and Semgrep report zero blocking findings.
- [ ] **DAST:** OWASP ZAP baseline scan (`.github/workflows/dast.yml`) completed against `walmerklx-console` and `walmerklx-gateway`.
- [ ] **License Compliance:** `scripts/supply_chain/check_licenses.py` passes against `security/license-policy.json`.
- [ ] **Dependency Lockfiles:** Pinned `requirements-services.lock` and `walmerklx-console/package-lock.json` (`npm ci --ignore-scripts`) up to date.

---

## 3. Container, SBOM, Signing & SLSA v1.1 Provenance

- [ ] **Reproducible Build:** `SOURCE_DATE_EPOCH`, `PYTHONHASHSEED=0`, pinned base images used on ephemeral GitHub-hosted runners.
- [ ] **Container Image Vulnerability Scan (Trivy):** `CRITICAL,HIGH` (`--ignore-unfixed=false`) shows **0 Critical** (`slo-critical-image-vulns`).
- [ ] **Exception Gate:** `scripts/supply_chain/check_exceptions.py` confirms **no expired** or undocumented Critical/High exceptions in `security/exceptions.yaml` (all `<= 90 days` with CODEOWNER approval).
- [ ] **SBOM Generated & Attached:** Syft SPDX JSON + CycloneDX JSON attached to every container image and release bundle.
- [ ] **Cryptographic Signing:** Sigstore Cosign keyless OIDC signature for container images (referenced by **immutable SHA-256 digest**); Authenticode signature for Windows `.exe` (`WIN_CSC_LINK` & `WIN_CSC_KEY_PASSWORD` present).
- [ ] **Build Provenance Attestation:** SLSA v1.1 provenance generated via `actions/attest-build-provenance` and verified in `verify-and-publish-release`.
- [ ] **Verification Checksums:** `SHA256SUMS` validated with `scripts/supply_chain/verify_release.py`.

---

## 4. Production Configuration & Fail-Closed Readiness

- [ ] Production environment uses `config/production.env.example` baseline:
  - [ ] `MOCK_LLM` disabled / `INTEGRATION_TEST` not `TRUE`.
  - [ ] No wildcard CORS (`*`) and no `localhost` URLs.
  - [ ] Live LLM provider API keys configured via secret manager (not committed).
  - [ ] SPIFFE/SPIRE trust domain = `prod.walmerklx.internal` (`exp <= 900s`).
  - [ ] `WALMERKLX_KMS_PROVIDER` & `WALMERKLX_KMS_KEY_ID` configured; zero private keys inside containers.
  - [ ] PostgreSQL with TLS (`sslmode=verify-full` recommended) + `FORCE ROW LEVEL SECURITY` + PITR enabled.
  - [ ] WORM object storage lock enabled; Redis `rediss://`; event bus mTLS.
- [ ] All services return healthy on `GET /health` and `GET /ready`.
- [ ] OpenTelemetry Collector receives traces/metrics/redacted JSON logs (`deploy/otel/otel-collector-config.yaml`).

---

## 5. AI-Specific Governance & Rollback Readiness

- [ ] Any new/updated agent has a complete entry in [AGENT_INVENTORY.md](AGENT_INVENTORY.md) and explicit `AgentAutonomyProfile`.
- [ ] Any new/updated tool is registered in `tool_registry.json` (DIFC labels) and has a typed `ToolContract` if executable.
- [ ] Any promoted model passed `POST /v1/models/evaluate` and is logged in [MODEL_INVENTORY.md](MODEL_INVENTORY.md).
- [ ] Policy changes tested with `/v1/policies/simulate` and rollback bundle verified (`/v1/policies/rollback`).
- [ ] `CHANGELOG.md` updated via `npm run changelog`.
- [ ] Post-deploy smoke test verifies: `401` on missing token, `403` on cross-tenant access, `403` on blocked shell/unapproved tool, and `100%` audit event emission.

---

## Release Sign-Off

| Field | Value |
| :--- | :--- |
| **Release Version / Tag** | `v__________` |
| **Artifact Digest(s)** | `sha256:__________` |
| **Release Manager / SRE** | ___________________ |
| **Security Lead / CODEOWNER** | ___________________ |
| **Date (UTC)** | `____-__-__` |
