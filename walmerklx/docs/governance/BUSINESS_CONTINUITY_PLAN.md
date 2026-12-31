# Business Continuity Plan (BCP) — Walmerklx

> **Document ID:** `GOV-BCP-001`  
> **NIST AI RMF Alignment:** `MANAGE 2.3`, `MANAGE 4.2`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Annual  
> **SLO Reference:** [`config/slos.yaml`](../../config/slos.yaml)

---

## 1. Purpose & Criticality Tiers

This plan ensures critical security-enforcement and business operations continue safely (or fail closed cleanly without data loss or security bypass) during infrastructure outages, upstream LLM failures, or personnel unavailability.

| Tier | Services | Target Availability | Degraded-Mode Behavior |
| :--- | :--- | :---: | :--- |
| **Tier 1 (Critical)** | `walmerklx-gateway` (`:8100`), `walmerklx-identity` (`:8101`), `walmerklx-policy` (`:8102`), `walmerklx-audit` (`:8106`) | `>= 99.9%` (`30d`) | **Fail closed.** Deny unverified requests rather than bypassing authz or audit. |
| **Tier 2 (High)** | `walmerklx-tool-gateway` (`:8104`), `walmerklx-model-gateway` (`:8105`), `walmerklx-admin-api` (`:8108`) | `>= 99.5%` | Model gateway trips circuit breaker and fails over strictly to approved live providers; tool gateway blocks mutations lacking policy/audit connectivity. |
| **Tier 3 (Standard)** | `walmerklx-agent-orchestrator` (`:8103`), `walmerklx-telemetry` (`:8107`) | `>= 99.0%` | Queue/pause async swarm runs; buffer telemetry; continue enforcing edge/policy controls. |
| **Tier 4 (Operator UI)** | `walmerklx-console` (`:8109`) | Best effort | Displays explicit `UNAVAILABLE`, `DISCONNECTED`, or `STALE` states (`rules.json`); direct authenticated APIs remain operational. |

---

## 2. Core Continuity Scenarios & Playbooks

### 2.1 Upstream LLM Provider Outage (Gemini / Groq)
- **Automated Control:** 3-state circuit breaker (`CLOSED` / `OPEN` / `HALF_OPEN`) in `walmerklx-model-gateway` isolates failing providers.
- **Failover:** Server-enforced `FallbackPolicyPayload` routes to approved live fallback models only (**never** to `DevOnlyMockProvider`).
- **Data-Policy Guard:** Fallback still enforces `max_data_classification`, `allowed_regions`, `training_opt_out`, and `zero_data_retention`. If no eligible fallback exists, requests fail closed (`503`).

### 2.2 Policy Engine / Identity Plane Degradation
- **Invariant:** No "fail-open" bypass is permitted.
- **Mitigation:** Multi-replica stateless deployment, cached short-lived SVIDs (rotated at `75%` TTL), and atomic policy rollback (`/v1/policies/rollback`).

### 2.3 High-Stakes Domain Outage (Manual Fallback)
- `medical_agent` → Clinicians revert immediately to standard EHR/manual triage protocols.
- `smart_city_agent` → Operators revert to manual municipal SCADA/dispatch control.
- `finance_agent` / `legal_agent` → Advisors proceed manually using source records.

### 2.4 Operator Console Unavailability
- Operators use authenticated CLI/API calls directly through `walmerklx-gateway` (`:8100`) and `walmerklx-admin-api` (`:8108`) for emergency quarantine or revocation.

### 2.5 Key Personnel Unavailability
- Maintain at least 2 authorized CODEOWNERS / on-call backups for: Security Lead, Platform Lead, SRE Lead, and DPO.
- Document break-glass access procedures for Cloud KMS/HSM and PostgreSQL backups (audited with dual control).

---

## 3. Testing & Maintenance

- Conduct tabletop continuity walkthroughs **annually** covering LLM outage, regional failure, and compromise of a domain swarm.
- Validate explicit UI degradation states (`UNAVAILABLE`, `STALE`, `DISCONNECTED`) in automated console contract tests.
