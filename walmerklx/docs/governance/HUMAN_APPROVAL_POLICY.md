# Human-Approval (HITL) Policy — Walmerklx

> **Document ID:** `GOV-POL-HITL-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.4`, `GOVERN 2.1–2.3`, `MAP 2.2`, `MANAGE 2.1–2.2`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Semi-Annual  
> **Enforcement Sources:** `walmerklx-tool-gateway/autonomy_control.py`, `walmerklx-policy/opaf/authorization_engine.py`, `walmerklx-agent-orchestrator/agents/*/agent.py`.

---

## 1. Purpose

This policy defines when autonomous AI agents may act independently, when they must escalate to a human reviewer, and how **dual control** is enforced technically (never by prompt instruction alone) to prevent automation bias and unapproved irreversible harm.

---

## 2. Six Canonical Autonomy Levels (`AutonomyLevel`)

| Level | Permitted Actions | Human Approval Required? | Assigned Swarms |
| :--- | :--- | :--- | :--- |
| `READ_ONLY` | Read-only queries against scoped data | No | *(Available for future read-only bots)* |
| `DRAFT_ONLY` | Generate drafts/plans; no state mutation | Yes before external use | `trifecta_agent` (`LOW` max) |
| `RECOMMENDATION` | Produce ranked advice/analyses; no direct execution | **Yes** — domain professional must execute | `medical_agent` (`HIGH` max), `legal_agent` (`HIGH` max) |
| `HUMAN_APPROVED_EXECUTION` | May execute high-impact mutations **only after** explicit approval | **Mandatory** per action / dual control | `finance_agent` (`CRITICAL`), `devsecops_agent` (`CRITICAL`), `smart_city_agent` (`HIGH`) |
| `BOUNDED_AUTOMATIC_EXECUTION` | Autonomous execution strictly within `MEDIUM` risk, call count, and USD caps | Required above `MEDIUM` or budget cap | `cyber_defense_agent` (`MEDIUM`, `$500` cap), `ecommerce_agent` (`MEDIUM`, `$1000` cap) |
| `FULLY_AUTOMATIC_EXECUTION` | Unattended execution (**strictly `LOW` risk only**) | No (monitored via telemetry/kill-switch) | *(None currently assigned)* |

---

## 3. Mandatory Dual-Control Action Categories

Any invocation in the 18 `HIGH_RISK_CATEGORIES` enforced by `walmerklx-tool-gateway/autonomy_control.py` requires **TWO independent, valid, non-expired, non-revoked controls**:

1. **Policy Approval:** valid `policy_decision_id` (`kind="policy"`), **AND**
2. **Human Confirmation:** valid `human_approval_id` (`kind="human"`), **OR** pre-approved workflow authorization (`workflow_id`, `kind="workflow"`).

**Covered High-Risk Categories:**
`money_movement`, `transfer_funds`, `data_deletion`, `delete_data`, `permission_change`, `change_permissions`, `grant_role`, `revoke_role`, `production_deployment`, `deploy_production`, `external_communication`, `send_email`, `medical_decision`, `legal_decision`, `financial_decision`, `security_policy_change`, `update_policy`, `update_security_policy`.

**Additional Irreversible Actions (`walmerklx-policy` `DEFAULT_IRREVERSIBLE_ACTIONS`):**
`delete_data`, `delete_audit_log`, `deploy_production`, `transfer_funds`, `terminate_agent`, `revoke_root_ca`, `disable_guardrails`, `export_secrets`.

---

## 4. Separation of Duties & Approver Requirements

- **No Self-Approval:** For data deletions and privileged changes, `approver != requested_by`.
- **Role-Scoped Approvers (Domain HITL Nodes):**
  - `finance_agent` (`wealth_advisory`) → Authorized Financial Advisor / Client
  - `medical_agent` (`chief_physician_synthesis`) → Attending Physician / Medical Board
  - `cyber_defense_agent` (`ciso_approval`) → SecOps Lead / CISO
  - `devsecops_agent` (`sre_approval`) → Lead SRE / DevSecOps Manager
  - `legal_agent` (`general_counsel_approval`) → General Counsel
  - `ecommerce_agent` (`vp_operations_approval`) → VP Supply Chain / Operations
  - `smart_city_agent` (`commissioner_approval`) → City Operations Commissioner
  - `trifecta_agent` (`study_plan_approval`) → Accredited Educator / Parent
- **Time-Bounded Approvals:** Every `ApprovalRecord` / `HumanApproval` carries an explicit `expires_at` timestamp and supports immediate revocation (`revoked=True`).
- **Context Required for Meaningful Review:** Approvers must see the `tenant_id`, `agent_id`, `tool_name`, sanitized arguments, estimated cost, risk classification, `dry_run` preview (where supported), and compensating rollback action before signing off.
- **Auditability:** Every approval and resulting decision is recorded with `approval_id`, `actor`, `policy_decision_id`, `policy_version`, and timestamp in the append-only audit ledger.
