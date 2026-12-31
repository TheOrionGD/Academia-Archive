# Walmerklx AI Governance & Compliance Framework

> **Framework Alignment:** [NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework) & **NIST AI 600-1 Generative AI Profile**  
> **System:** Walmerklx Zero-Trust Multi-Agent Security Platform  
> **Version:** `1.0.0` (Snapshot Date: `2026-12-31`)  
> **Repository Evidence Baseline:** Source-implemented controls under `walmerklx-*/`, `walmerklx_platform/`, `config/`, `deploy/`, `security/`, and `docs/`.

---

## 1. Purpose

This directory organizes Walmerklx's governance, risk management, measurement, and compliance documentation using the four core functions of **NIST AI RMF 1.0** (**GOVERN**, **MAP**, **MEASURE**, **MANAGE**) and the generative-AI risk categories defined in the **NIST AI 600-1 Generative AI Profile** (including confabulation, information integrity, data privacy, information security, human-AI configuration, dangerous/CBRN or harmful content, supply chain, and value-chain transparency).

> **Evidentiary Honesty Notice:** Controls marked **Implemented (Source)** exist in code/configuration in this repository. Controls marked **Operational / Target** require external infrastructure, deployment configuration, or organizational sign-off (e.g., live SPIRE clusters, Cloud KMS/HSM, GitHub rulesets, Authenticode signing secrets, named on-call rotations) before production compliance claims apply.

---

## 2. Document Index Mapped to NIST AI RMF 1.0

| # | Document | Primary NIST AI RMF Function(s) | Key NIST GenAI Profile (AI 600-1) Themes |
| :-: | :--- | :--- | :--- |
| — | [README.md](README.md) | **GOVERN** | Governance structure, roles, document hierarchy |
| 1 | [SYSTEM_SECURITY_PLAN.md](SYSTEM_SECURITY_PLAN.md) | **GOVERN**, **MANAGE** | Information security, system boundaries, control baseline |
| 2 | [THREAT_MODEL.md](THREAT_MODEL.md) | **MAP**, **MEASURE** | Prompt injection, data exfiltration, rogue agents, supply chain |
| 3 | [DATA_FLOW_DIAGRAMS.md](DATA_FLOW_DIAGRAMS.md) | **MAP** | Data provenance, trust boundaries, tenant isolation |
| 4 | [AI_SYSTEM_INVENTORY.md](AI_SYSTEM_INVENTORY.md) | **MAP**, **GOVERN** | System catalog, intended use, deployment topology |
| 5 | [AGENT_INVENTORY.md](AGENT_INVENTORY.md) | **MAP**, **GOVERN** | Autonomy levels, tool permissions, HITL gates (8 swarms / 80 subagents) |
| 6 | [TOOL_INVENTORY.md](TOOL_INVENTORY.md) | **MAP**, **MANAGE** | DIFC labels, schemas, SSRF/FS/shell guards, dual control |
| 7 | [MODEL_INVENTORY.md](MODEL_INVENTORY.md) | **MAP**, **GOVERN** | Approved providers, versions, ZDR, training opt-out, residency |
| 8 | [RISK_REGISTER.md](RISK_REGISTER.md) | **MAP**, **MANAGE** | Risk scoring, treatment plans, GenAI risk tracking, residual risk |
| 9 | [DATA_CLASSIFICATION_POLICY.md](DATA_CLASSIFICATION_POLICY.md) | **GOVERN**, **MAP** | `PUBLIC / INTERNAL / CONFIDENTIAL / RESTRICTED` handling & DLP |
| 10 | [HUMAN_APPROVAL_POLICY.md](HUMAN_APPROVAL_POLICY.md) | **GOVERN**, **MANAGE** | Human-AI configuration, dual control, irreversible actions |
| 11 | [INCIDENT_RESPONSE_PLAN.md](INCIDENT_RESPONSE_PLAN.md) | **MANAGE** | AI incident triage, SOAR quarantine, kill-switch, forensics |
| 12 | [BUSINESS_CONTINUITY_PLAN.md](BUSINESS_CONTINUITY_PLAN.md) | **MANAGE** | Critical service continuity, degraded modes, provider failover |
| 13 | [DISASTER_RECOVERY_PLAN.md](DISASTER_RECOVERY_PLAN.md) | **MANAGE** | RPO `< 5m`, RTO `< 30m`, PITR, WORM recovery, DR drills |
| 14 | [VULNERABILITY_DISCLOSURE_POLICY.md](VULNERABILITY_DISCLOSURE_POLICY.md) | **GOVERN**, **MANAGE** | Coordinated disclosure, safe harbor, remediation SLAs |
| 15 | [PRIVACY_IMPACT_ASSESSMENT.md](PRIVACY_IMPACT_ASSESSMENT.md) | **MAP**, **MEASURE** | Data privacy, DLP/PII redaction, crypto-shredding, retention |
| 16 | [MODEL_EVALUATION_REPORT.md](MODEL_EVALUATION_REPORT.md) | **MEASURE** | Benchmark metrics, safety gates, promotion thresholds |
| 17 | [RELEASE_SECURITY_CHECKLIST.md](RELEASE_SECURITY_CHECKLIST.md) | **MEASURE**, **MANAGE** | SLSA v1.1 L3, SBOM, Cosign, Trivy, exception gating |

---

## 3. Governance Roles & Ownership Matrix

Because Walmerklx is currently maintained as a repository with role-based operational definitions (see [`CODEOWNERS`](../../.github/CODEOWNERS)), ownership is assigned to **canonical roles**. Before production deployment, organizations must bind named individuals and backup owners to each role.

| Governance Role | Primary Responsibilities | Current Default Assignment |
| :--- | :--- | :--- |
| **System Owner / Executive Sponsor** | Accountable for overall AI risk acceptance, budget, and policy approval | Repository Maintainer (`@TheOrionGD`) — *assign named exec in prod* |
| **Security Lead / CISO** | Approves threat models, vulnerability exceptions (`security/exceptions.yaml`), SSP, IRP | Security Lead / `@TheOrionGD` |
| **Platform Engineering Lead** | Owns gateway, identity (SPIFFE/SPIRE), policy, orchestrator, tool/model gateways | Platform Engineering Team |
| **Data Protection Officer (DPO) / Privacy Lead** | Owns PIA, data classification, retention, deletion/crypto-shredding workflows | Privacy / Legal Lead |
| **Domain Risk Owners** | Sign off domain-specific HITL gates (Finance, Medical, Legal, Cyber, DevSecOps, E-Commerce, Smart City, Education) | See [AGENT_INVENTORY.md](AGENT_INVENTORY.md) |
| **SRE / On-Call Lead** | Owns SLOs (`config/slos.yaml`), BCP/DR drills, failover, telemetry | SRE / Operations Team |

---

## 4. Review Cadence

| Artifact Category | Minimum Review Cadence | Event-Driven Trigger |
| :--- | :--- | :--- |
| **Inventories (AI System, Agent, Tool, Model)** | Quarterly | New agent, tool, model, or autonomy level change |
| **Threat Model & Risk Register** | Quarterly | New attack vector, P1/P2 incident, architecture change |
| **Policies (Data Classification, Human Approval, VDP)** | Semi-annually | Regulatory update or control failure |
| **Model Evaluation Report** | Per model promotion / quarterly | Model version drift or benchmark regression |
| **SSP, BCP, DRP, IRP, PIA** | Annually | Major release, data-store change, or DR drill failure |
| **Release Security Checklist** | Per release | Every SemVer tag / production deployment |

---

## 5. Related Repository Sources

- [`docs/ARCHITECTURE.md`](../ARCHITECTURE.md) & [`docs/PRODUCTION_DEPLOYMENT_ARCHITECTURE.md`](../PRODUCTION_DEPLOYMENT_ARCHITECTURE.md)
- [`docs/PRODUCTION_DATA_ARCHITECTURE.md`](../PRODUCTION_DATA_ARCHITECTURE.md)
- [`docs/AUTHORIZATION_MODEL_ASVS.md`](../AUTHORIZATION_MODEL_ASVS.md)
- [`docs/WORKLOAD_IDENTITY.md`](../WORKLOAD_IDENTITY.md)
- [`docs/SUPPLY_CHAIN_SECURITY.md`](../SUPPLY_CHAIN_SECURITY.md)
- [`docs/OBSERVABILITY.md`](../OBSERVABILITY.md)
- [`config/slos.yaml`](../../config/slos.yaml)
- [`walmerklx-agent-orchestrator/docs/benchmark-report.md`](../../walmerklx-agent-orchestrator/docs/benchmark-report.md)
