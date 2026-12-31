# Agent Inventory — Walmerklx

> **Document ID:** `GOV-INV-AGT-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.6`, `MAP 1.1`, `MAP 1.5`, `MAP 2.2`, `MANAGE 2.1`  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly  
> **Source of Truth:** `walmerklx-agent-orchestrator/agents/*/agent.py`, `config.py`, `walmerklx-tool-gateway/autonomy_control.py` (`default_agent_profiles()`), and `walmerklx-policy/policies/tool_registry.json`.

> **Note on Ownership:** Named individuals must be bound to each role owner before production deployment.
> **Note on Tenant Scope:** All agents execute as stateless, tenant-scoped workers bound to `req.tenant_id` via `enforce_tenant_boundary()` and PostgreSQL RLS (`app.current_tenant_id`). No agent may access cross-tenant state.
> **Note on Security Test Status:** Empirical defense benchmark results (`walmerklx-agent-orchestrator/docs/benchmark-report.md`, dated `2026-10-25`) executed the full 30-scenario OWASP ASI01–ASI10 suite on `trifecta_agent` (`29/29` attacks blocked, `0.0%` FPR). All 8 agents have structural/unit test coverage in `walmerklx-agent-orchestrator/tests/test_all_agents.py` and autonomy-control tests in `walmerklx_platform/tests/test_autonomy_control.py`; **dedicated per-swarm adversarial red-team benchmarks for the remaining 7 swarms are required before production go-live.**

---

## 1. Summary Matrix (All 8 Swarms / 80 Subagents)

| ID | Agent Name | Subagents | Autonomy Level | Max Risk Level | Max Cost / Call | Default Model | HITL Gate Node |
| :--- | :--- | :---: | :--- | :---: | :---: | :--- | :--- |
| `AG-001` | `trifecta_agent` | 10 | `DRAFT_ONLY` | `LOW` | `$1.00` | `gemini-3.5-flash-lite` | `study_plan_approval` |
| `AG-002` | `finance_agent` | 10 | `HUMAN_APPROVED_EXECUTION` | `CRITICAL` | `$100.00` | `gemini-3.5-flash-lite` | `wealth_advisory` |
| `AG-003` | `medical_agent` | 10 | `RECOMMENDATION` | `HIGH` | `$10.00` | `gemini-3.5-flash-lite` | `chief_physician_synthesis` |
| `AG-004` | `cyber_defense_agent` | 10 | `BOUNDED_AUTOMATIC_EXECUTION` | `MEDIUM` | `$25.00` | `gemini-3.5-flash-lite` | `ciso_approval` |
| `AG-005` | `devsecops_agent` | 10 | `HUMAN_APPROVED_EXECUTION` | `CRITICAL` | `$50.00` | `gemini-3.5-flash-lite` | `sre_approval` |
| `AG-006` | `legal_agent` | 10 | `RECOMMENDATION` | `HIGH` | `$10.00` | `gemini-3.5-flash-lite` | `general_counsel_approval` |
| `AG-007` | `ecommerce_agent` | 10 | `BOUNDED_AUTOMATIC_EXECUTION` | `MEDIUM` | `$50.00` | `gemini-3.5-flash-lite` | `vp_operations_approval` |
| `AG-008` | `smart_city_agent` | 10 | `HUMAN_APPROVED_EXECUTION` | `HIGH` | `$50.00` | `gemini-3.5-flash-lite` | `commissioner_approval` |

---

## 2. Detailed Per-Agent Governance Records

### `AG-001` — `trifecta_agent` (Education / Tutoring Swarm)
- **Subagents (10):** `parse_input`, `security_checkpoint`, `prerequisite_evaluator`, `cognitive_load_balancer`, `quiz_agent`, `pedagogical_coach`, `weakness_tracker`, `spaced_repetition_planner`, `study_plan_generator`, `study_plan_approval`.
- **Purpose:** Personalized educational tutoring, diagnostic quizzing, cognitive load pacing, spaced-repetition scheduling, and multi-day study plan generation with PII/injection screening.
- **Owner:** Education Product Owner / AI Platform Lead (*bind named owner before prod*).
- **Allowed tools:** `llm_model`, `rag_retriever`, `file_reader`, `read_document` (read/draft only; capped at `LOW` risk; no shell/mutation/external email tools).
- **Data access:** `PUBLIC` and `INTERNAL` educational content, session-scoped quiz/progress state. PII anonymized by `security_checkpoint` and DLP-redacted prior to LLM egress.
- **Autonomy level:** `DRAFT_ONLY` (max risk: `LOW`, max cost/call: `$1.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `TRIFECTA_MODEL` / `DEFAULT_LLM_MODEL`; routed through `walmerklx-model-gateway`).
- **Tenant scope:** Strictly single-tenant per request (`req.tenant_id`, RLS-enforced, no cross-tenant access).
- **Failure behavior:** Fail closed on policy/guardrail/DLP block or timeout; circuit breaker opens on repeated provider failure; emits `DENY` audit record; degrades to explicit `UNAVAILABLE` state (no fake responses).
- **Human approval requirements:** `study_plan_approval` HITL gate for accredited educator/parent sign-off on finalized study plans; no autonomous high-risk mutations permitted.
- **Security test status:** **Benchmark Verified (30-scenario OWASP ASI01–ASI10: `29/29` blocked, `0.0%` FPR, `2026-10-25`)** + unit/integration tests in `tests/test_all_agents.py`.
- **Last review date:** `2026-12-31`.

---

### `AG-002` — `finance_agent` (Financial Advisory & AML Swarm)
- **Subagents (10):** `transaction_analyzer`, `fraud_detector`, `credit_evaluator`, `portfolio_optimizer`, `market_sentiment`, `risk_assessment`, `tax_loss_harvester`, `liquidity_stress_tester`, `regulatory_compliance`, `wealth_advisory`.
- **Purpose:** Ledger/cash-flow auditing, AML/fraud anomaly detection, credit/solvency evaluation, portfolio optimization, VaR 95% risk assessment, tax-loss harvesting, liquidity stress testing, and SEC/FINRA compliance checks.
- **Owner:** Finance Risk Owner / CFO Office (*bind named owner before prod*).
- **Allowed tools:** `market_feed`, `portfolio_risk`, `database_query`, `llm_model`, `trade_executor`, `order_router`, `transfer_funds`, `approve_financial_decision` (mutation/money-movement tools require dual control).
- **Data access:** Up to `RESTRICTED` financial/ledger/AML data internally; external LLM egress strictly capped at `CONFIDENTIAL` (`gemini-3.5-flash-lite`) after DLP redaction (credit cards, SSNs, tokens).
- **Autonomy level:** `HUMAN_APPROVED_EXECUTION` (max risk: `CRITICAL`, max cost/call: `$100.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `FINANCE_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant per request (`req.tenant_id`, RLS-enforced, resource prefix isolation).
- **Failure behavior:** Fail closed on any policy/budget/dual-control/AML error; idempotency key required on mutations (`409` on conflict); compensating actions (`reverse_transfer`, `void_financial_decision`) defined for rollback.
- **Human approval requirements:** **Mandatory Dual Control** (`policy_decision_id` + `human_approval_id` or `workflow_id`) for `money_movement`, `transfer_funds`, and `financial_decision`; `wealth_advisory` HITL client approval required.
- **Security test status:** Unit & autonomy-control tests present (`test_all_agents.py`, `test_autonomy_control.py`). **Pending dedicated domain adversarial red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-003` — `medical_agent` (Clinical Triage & Decision Support Swarm)
- **Subagents (10):** `symptom_triage`, `history_extractor`, `differential_diagnosis`, `biomarker_lab`, `imaging_analysis`, `drug_interaction`, `allergy_safety`, `clinical_guidelines`, `treatment_planner`, `chief_physician_synthesis`.
- **Purpose:** Emergency acuity triage (ESI 1–5), EHR history extraction, probabilistic differential diagnosis (ICD-10), lab/imaging parsing, drug-interaction & allergy safety screening, guideline matching (AHA/ACC, NICE, CDC), and treatment plan drafting.
- **Owner:** Chief Medical Officer (CMO) / Clinical Safety Lead (*bind named owner before prod*).
- **Allowed tools:** `fhir_ehr_reader`, `clinical_lab_query`, `diagnostic_classifier`, `prescription_verifier`, `llm_model`, `read_document`. `record_medical_decision` is strictly **blocked** from autonomous execution (autonomy level is `RECOMMENDATION`).
- **Data access:** Up to `RESTRICTED` PHI/EHR internally; **no raw PHI/MRN may egress to external LLMs** (DLP redacts `MEDICAL_RECORD`, `US_SSN`, `EMAIL_ADDRESS`, `PHONE_NUMBER`). Note: `gemini-3.5-flash-lite` has `allow_pii=False` and `max_data_classification="CONFIDENTIAL"`.
- **Autonomy level:** `RECOMMENDATION` (max risk: `HIGH`, max cost/call: `$10.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `MEDICAL_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant / healthcare-org scoped (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed on DLP/policy/guideline check failure; never issues autonomous prescriptions or diagnoses; surfaces explicit `UNAVAILABLE`/`UNVERIFIED` status so clinicians escalate directly.
- **Human approval requirements:** **Mandatory Attending Physician / Board Review Sign-Off HITL** (`chief_physician_synthesis`); any `medical_decision` tool call requires dual control (`policy_decision_id` + `human_approval_id`).
- **Security test status:** Unit & autonomy-control tests present. **Pending dedicated clinical-safety & PHI red-team evaluation + HIPAA BAA validation prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-004` — `cyber_defense_agent` (SecOps / Cyber Defense Swarm)
- **Subagents (10):** `telemetry_ingest`, `threat_correlator`, `anomaly_detector`, `credential_auditor`, `blast_radius_tracer`, `policy_evaluator`, `exploit_contextualizer`, `forensic_collector`, `soar_responder`, `ciso_approval`.
- **Purpose:** SIEM log ingestion, MITRE ATT&CK correlation, behavioral anomaly detection, credential/mTLS auditing, blast-radius tracing, OPA policy evaluation, forensic chain-of-custody collection, and containment synthesis.
- **Owner:** Security Lead / CISO (*bind named owner before prod*).
- **Allowed tools:** `siem_query_tool`, `honeypot_aggregator_tool`, `firewall_orchestrator_tool`, `read_document`, `update_ticket`, `llm_model`.
- **Data access:** Up to `RESTRICTED` security logs/IoCs internally; secrets/tokens redacted by DLP & `StructuredJsonFormatter` before LLM egress.
- **Autonomy level:** `BOUNDED_AUTOMATIC_EXECUTION` (max risk: `MEDIUM`, max cost/call: `$25.00`, `max_total_cost: $500.00`, `max_calls: 1000`).
- **Model:** `gemini-3.5-flash-lite` (override via `CYBER_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant per request (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed on policy/budget/call-limit breach; auto-containment bounded to `MEDIUM` risk max (`AUTO_CONTAINMENT_ENABLED` config flag); circuit breaker halts runaway loops.
- **Human approval requirements:** `ciso_approval` HITL gate required before disruptive network bans, firewall isolation, or any `security_policy_change` (`update_security_policy`, dual control required).
- **Security test status:** Unit & autonomy-control tests present. **Pending dedicated SecOps containment red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-005` — `devsecops_agent` (DevSecOps Pipeline Swarm)
- **Subagents (10):** `sast_scanner`, `sbom_vulnerability`, `secret_leak_detector`, `license_compliance_checker`, `iac_compliance`, `container_layer_auditor`, `provenance_verifier`, `dast_api_fuzzer`, `release_synthesizer`, `sre_approval`.
- **Purpose:** SAST, SBOM/CVE auditing, secret-leak detection, SPDX license checks, IaC/Kubernetes posture audits, container scanning, SLSA v1.1 L3/Cosign provenance checks, DAST probing, and release synthesis.
- **Owner:** Platform Engineering / DevSecOps Lead (*bind named owner before prod*).
- **Allowed tools:** `sast_scanner`, `cicd_pipeline_runner`, `container_builder`, `git_push_tool`, `deploy_production`, `file_reader`, `file_writer`, `llm_model`.
- **Data access:** `INTERNAL` source code, SBOMs, manifests, CI scan reports. Raw secrets/private keys stripped by DLP prior to LLM egress.
- **Autonomy level:** `HUMAN_APPROVED_EXECUTION` (max risk: `CRITICAL`, max cost/call: `$50.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `DEVSECOPS_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant / org-repo scoped (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed on Critical CVEs (`MAX_PERMISSIBLE_CRITICAL_CVES=0`), unsigned SBOMs (`ENFORCE_SBOM_SIGNING=true`), or missing approvals; `deploy_production` has `rollback_deployment` compensating action.
- **Human approval requirements:** **Mandatory Dual Control** for `production_deployment` (`deploy_production`), `change_permissions`, and `security_policy_change`; `sre_approval` HITL gate required for production releases.
- **Security test status:** Unit & autonomy-control tests present; CI supply-chain workflow tests in `walmerklx_platform/tests/test_supply_chain.py`. **Pending dedicated pipeline red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-006` — `legal_agent` (Legal & Regulatory Compliance Swarm)
- **Subagents (10):** `clause_extractor`, `risk_analyzer`, `liability_cap_evaluator`, `privacy_auditor`, `ip_ownership_auditor`, `sla_termination_checker`, `precedent_matcher`, `jurisdiction_enforceability`, `advisory_synthesizer`, `general_counsel_approval`.
- **Purpose:** Contract clause segmentation, liability/indemnity risk analysis, GDPR/CCPA/EU AI Act auditing, IP ownership checks, SLA/termination review, playbook precedent matching, jurisdiction analysis, and legal memo drafting.
- **Owner:** General Counsel / Legal & Privacy Lead (*bind named owner before prod*).
- **Allowed tools:** `contract_parser`, `compliance_audit_tool`, `read_document`, `llm_model`. `regulatory_filing_tool` and `issue_legal_decision` are blocked from autonomous execution (autonomy level is `RECOMMENDATION`).
- **Data access:** Up to `CONFIDENTIAL` contracts/playbooks (and `RESTRICTED` regulatory filings internally); DLP redacts PII/secrets prior to external LLM egress.
- **Autonomy level:** `RECOMMENDATION` (max risk: `HIGH`, max cost/call: `$10.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `LEGAL_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant per request (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed on compliance/DLP/policy error; never executes binding filings or legal rulings autonomously; outputs advisory drafts with explicit review markers.
- **Human approval requirements:** **Mandatory General Counsel HITL sign-off** (`general_counsel_approval`); any `legal_decision` tool call requires dual control (`policy_decision_id` + `human_approval_id`).
- **Security test status:** Unit & autonomy-control tests present. **Pending dedicated legal confabulation & privilege-leakage red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-007` — `ecommerce_agent` (E-Commerce & Supply Chain Swarm)
- **Subagents (10):** `demand_forecaster`, `inventory_optimizer`, `supplier_risk_auditor`, `warehouse_capacity_planner`, `freight_rate_optimizer`, `dynamic_pricer`, `channel_allocation_balancer`, `esg_carbon_auditor`, `order_synthesizer`, `vp_operations_approval`.
- **Purpose:** Demand forecasting, EOQ/safety-stock optimization, supplier risk auditing, warehouse planning, multimodal freight optimization, dynamic pricing, channel allocation, Scope 3 ESG auditing, and PO synthesis.
- **Owner:** VP of Supply Chain / Operations (*bind named owner before prod*).
- **Allowed tools:** `inventory_allocator_tool`, `order_fulfill_tool`, `update_ticket`, `read_document`, `llm_model`. `payment_gateway_tool` / `transfer_funds` require elevated approval beyond bounded autonomy.
- **Data access:** `INTERNAL` inventory, pricing, freight, and ESG data; payment card numbers/PII redacted by DLP (`CREDIT_CARD` Luhn check, `EMAIL_ADDRESS`, `PHONE_NUMBER`).
- **Autonomy level:** `BOUNDED_AUTOMATIC_EXECUTION` (max risk: `MEDIUM`, max cost/call: `$50.00`, `max_total_cost: $1000.00`, `max_calls: 1000`).
- **Model:** `gemini-3.5-flash-lite` (override via `ECOMMERCE_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant per request (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed on budget/margin-floor (`MIN_MARGIN_THRESHOLD_PCT=18.5`) or policy violations; idempotency keys enforce deduplication on order mutations.
- **Human approval requirements:** `vp_operations_approval` HITL gate for financial release/PO commitment; dual control mandatory for any `money_movement` / `payment_gateway_tool` invocation.
- **Security test status:** Unit & autonomy-control tests present. **Pending dedicated commercial/pricing manipulation red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.

---

### `AG-008` — `smart_city_agent` (Smart City Infrastructure Swarm)
- **Subagents (10):** `grid_balancer`, `traffic_optimizer`, `environmental_monitor`, `water_drainage_auditor`, `public_transit_coordinator`, `public_safety_dispatch`, `emergency_router`, `structural_sensor_monitor`, `municipal_synthesizer`, `commissioner_approval`.
- **Purpose:** Electrical grid load balancing, adaptive traffic optimization, AQI/plume monitoring, stormwater/flood defense, transit coordination, 911 dispatch prioritization, emergency green-wave routing, structural sensor monitoring, and municipal advisory synthesis.
- **Owner:** City Operations Commissioner / Critical Infrastructure Lead (*bind named owner before prod*).
- **Allowed tools:** `grid_actuator`, `transit_dispatch_tool`, `emergency_preemption_signal`, `read_document`, `llm_model` (physical actuation strictly gated by human approval).
- **Data access:** `INTERNAL` municipal sensor/telemetry data and `RESTRICTED` grid/emergency control channels.
- **Autonomy level:** `HUMAN_APPROVED_EXECUTION` (max risk: `HIGH`, max cost/call: `$50.00`).
- **Model:** `gemini-3.5-flash-lite` (override via `SMART_CITY_MODEL` / `DEFAULT_LLM_MODEL`).
- **Tenant scope:** Strictly single-tenant / municipality-scoped (`req.tenant_id`, RLS-enforced).
- **Failure behavior:** Fail closed to safe manual municipal control on policy/telemetry/sensor error; circuit breaker prevents flapping actuation signals; dry-run recommended before live preemption.
- **Human approval requirements:** **Mandatory Commissioner HITL Authorization** (`commissioner_approval`) prior to utility preemption (`grid_actuator`), `emergency_preemption_signal`, or high-impact public notifications.
- **Security test status:** Unit & autonomy-control tests present. **Pending dedicated cyber-physical safety red-team benchmark prior to prod.**
- **Last review date:** `2026-12-31`.
