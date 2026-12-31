# Incident Response Plan (IRP) — Walmerklx

> **Document ID:** `GOV-IRP-001`  
> **NIST AI RMF Alignment:** `MANAGE 2.4`, `MANAGE 4.1–4.3`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Annual / Post-Incident

---

## 1. Purpose & Scope

This plan defines detection, triage, containment, eradication, recovery, and post-incident review procedures for **security, privacy, and AI-specific incidents** affecting Walmerklx (`SYS-001`–`SYS-010`), including prompt-injection breaches, rogue agents, cross-tenant leakage, credential compromise, DLP/PHI leaks, supply-chain advisories, and unapproved high-risk tool executions.

---

## 2. Severity Classification & Target Response Times

> **Note:** Target SLAs below are recommended operational baselines. Formal on-call binding and external customer notification SLAs must be finalized prior to production launch (see `docs/SECURITY.md`).

| Severity | Definition / Examples | Initial Ack Target | Containment Target | Escalation |
| :--- | :--- | :---: | :---: | :--- |
| **SEV-1 (Critical)** | Active cross-tenant data leak, unauthorized `CRITICAL` tool mutation, compromised signing key/KMS, unauthenticated prod tool call (`> 0`) | `15 min` | `1 hour` | CISO + System Owner + DPO + Executive |
| **SEV-2 (High)** | Sustained prompt-injection bypass, DLP/PII egress to LLM, rogue agent loop, critical CVE in prod image, audit pipeline outage | `30 min` | `4 hours` | Security Lead + Platform Lead + SRE |
| **SEV-3 (Medium)** | Elevated false positives/negatives, circuit-breaker flapping, single-agent anomaly, High CVE with compensating control | `4 hours` | `2 business days` | On-Call Engineer + Component Owner |
| **SEV-4 (Low)** | Policy tuning request, minor telemetry gap, non-exploitable informational finding | `1 business day` | Next sprint | Component Owner |

---

## 3. Lifecycle Procedures

### 3.1 Detection & Triage
Monitor OpenTelemetry signals (`walmerklx-telemetry` `:8107`) and SIEM alerts for:
- `walmerklx.security.unauthenticated_tool_calls.total > 0` (immediate **SEV-1**)
- `walmerklx.security.prompt_injection.total` spikes
- `walmerklx.security.dlp.total` (especially `CRITICAL` rules: AWS keys, private keys, Stripe keys, SSNs, credit cards)
- `walmerklx.circuit_breaker.trips.total` & `walmerklx.sandbox.timeouts.total`
- Sudden Bayesian trust score drops or semantic drift spikes

### 3.2 Containment (AI-Specific Fast Actions)
1. **Quarantine Agent / Revoke Capability:** Call `walmerklx-admin-api` (`:8108`) SOAR quarantine or revoke the compromised `capability_id` / JWT-SVID in `walmerklx-identity` (`:8101`).
2. **Global or Tenant Kill-Switch:** Halt affected swarm workflows on `walmerklx-admin-api` (`:8108`).
3. **Revoke Compromised Model:** `POST /v1/models/{model_name}/revoke` (`admin:models` scope) to immediately block a drifted or compromised model.
4. **Revoke Approvals / Rotate Credentials:** Set `revoked=True` on affected `ApprovalRecord`s; rotate KMS/API keys and trigger SVID rotation.
5. **Compensating Rollback:** Where a mutation executed, invoke the tool's defined `compensating_action` (e.g., `rollback_deployment`, `restore_permissions`, `restore_snapshot`, `reverse_transfer`, `rollback_policy_bundle`).

### 3.3 Forensic Preservation
- Export relevant `audit_events` and sealed Merkle batch receipts from `walmerklx-audit` (`:8106`) and WORM object storage.
- Correlate all records using the 11-field `WorkloadRequestContext` (`trace_id`, `request_id`, `tenant_id`, `agent_id`, `capability_id`, `policy_decision_id`).
- Preserve raw logs safely **without** posting secrets, tokens, or PII into tickets or chat channels.

### 3.4 Eradication & Recovery
- Patch root cause (code, policy bundle, guardrail vector, or dependency).
- Validate policy changes using `/v1/policies/simulate` before activating; verify atomic rollback path.
- Restore affected data via PITR if needed (see [DISASTER_RECOVERY_PLAN.md](DISASTER_RECOVERY_PLAN.md)).
- Re-enable quarantined agents gradually under elevated monitoring.

### 3.5 Post-Incident Review (Blameless)
Within **5 business days** of SEV-1/SEV-2 closure:
- Document root cause, timeline, blast radius, affected tenants, and detection/containment latency.
- Update [THREAT_MODEL.md](THREAT_MODEL.md), [RISK_REGISTER.md](RISK_REGISTER.md), and automated regression tests (`tests/`).
- Record regulatory notifications (e.g., GDPR 72-hour breach notification if personal data was exposed) via DPO / Legal.
