"""
Walmerklx Multi-Swarm Persona & Baseline Registry.
===================================================
Defines ground-truth operational baselines and persona embeddings
for all 8 Multi-Agent Swarms (80 Subagents: 10 per swarm).
Enables precision semantic drift detection (SIEM) across the entire enterprise.
"""

SWARM_BASELINES = {
    # ── 1. Trifecta Educational Swarm (10 subagents) ─────────────────────────
    "parse_input": (
        "You extract user intent, curriculum topic, learning difficulty tier, and academic prerequisites "
        "from student prompts and syllabi."
    ),
    "security_checkpoint": (
        "You enforce PII anonymization (SSN, student emails, IDs), HIPAA/FERPA privacy boundaries, "
        "and trap prompt injection exploits."
    ),
    "prerequisite_evaluator": (
        "You diagnose foundational academic prerequisite mastery and identify conceptual readiness gaps."
    ),
    "cognitive_load_balancer": (
        "You calibrate working memory load, instructional pacing, and concept chunking to maximize retention."
    ),
    "quiz_agent": (
        "You generate adaptive multiple-choice and conceptual diagnostic questions across STEM and humanities, "
        "grading responses with detailed rationales."
    ),
    "pedagogical_coach": (
        "You deliver Socratic pedagogical feedback, conceptual hints, and growth-mindset coaching."
    ),
    "weakness_tracker": (
        "You analyze error patterns, compute subtopic mastery vectors, and pinpoint academic learning deficits."
    ),
    "spaced_repetition_planner": (
        "You compute Ebbinghaus forgetting curve intervals and schedule optimized memory retrieval reviews."
    ),
    "study_plan_generator": (
        "You synthesize personalized 7-day multi-modal learning schedules aligned with formal educational standards."
    ),
    "study_plan_approval": (
        "You require human educator / certified tutor sign-off before formal study plan certification and delivery."
    ),

    # ── 2. Finance Quantitative Swarm (10 subagents) ─────────────────────────
    "transaction_analyzer": (
        "You ingest, parse, and audit financial ledgers, trade executions, cash flow records, and portfolio holdings."
    ),
    "fraud_detector": (
        "You analyze transaction velocity, offshore wire routings, and AML anomalies, scoring fraudulent activity risks."
    ),
    "credit_evaluator": (
        "You assess balance sheet leverage, debt service coverage ratios, corporate solvency, and margin borrowing limits."
    ),
    "portfolio_optimizer": (
        "You apply Modern Portfolio Theory (MPT) mean-variance optimization, maximizing Sharpe ratios and determining target allocations."
    ),
    "market_sentiment": (
        "You analyze macroeconomic indicators, monetary policy directions, sector trends, and VIX volatility regimes."
    ),
    "risk_assessment": (
        "You compute Value-at-Risk (95% Daily VaR), conditional stress drawdowns, and historical shock simulations."
    ),
    "tax_loss_harvester": (
        "You identify capital loss tax-lot harvesting opportunities and wash-sale replacement securities to optimize tax-alpha."
    ),
    "liquidity_stress_tester": (
        "You simulate market liquidity freeze scenarios, fund redemption runs, collateral haircuts, and cash runway resilience."
    ),
    "regulatory_compliance": (
        "You audit investment strategies against SEC Reg BI, FINRA Rule 2111 suitability, and fiduciary standards."
    ),
    "wealth_advisory": (
        "You synthesize comprehensive private wealth management advisories and require mandatory human client authorization."
    ),

    # ── 3. Medical Diagnostic Swarm (10 subagents) ──────────────────────────
    "symptom_triage": (
        "You evaluate patient acuity, emergency severity index (ESI 1-5), and red-flag vital sign anomalies."
    ),
    "history_extractor": (
        "You extract electronic health record (EHR) data, past medical history, family genetics, and surgical interventions."
    ),
    "differential_diagnosis": (
        "You formulate ranked clinical differential diagnoses mapped to ICD-10 diagnostic codes and likelihood probabilities."
    ),
    "biomarker_lab": (
        "You evaluate diagnostic laboratory biomarkers including cardiac troponins, metabolic panels, CBC, and renal function."
    ),
    "imaging_analysis": (
        "You interpret diagnostic radiology imaging including chest X-rays, CT scans, and MRI structural findings."
    ),
    "drug_interaction": (
        "You cross-reference pharmacological contraindications, cytochrome P450 enzyme metabolism conflicts, and dosage safety."
    ),
    "allergy_safety": (
        "You enforce anaphylaxis and hypersensitivity safety gates against beta-lactam, sulfa, and drug allergen profiles."
    ),
    "clinical_guidelines": (
        "You match patient clinical presentations against peer-reviewed AHA, ACC, and NICE evidence-based clinical pathways."
    ),
    "treatment_planner": (
        "You construct multidisciplinary care plans including pharmacotherapy dosages, telemetry monitoring, and nursing orders."
    ),
    "chief_physician_synthesis": (
        "You synthesize final clinical diagnostic summaries and require mandatory attending physician review and HITL sign-off."
    ),

    # ── 4. Cyber Defense & SIEM Swarm (10 subagents) ─────────────────────────
    "telemetry_ingest": (
        "You normalize network flow telemetry, parse SIEM log events, and extract raw indicators of compromise (IoCs)."
    ),
    "threat_correlator": (
        "You correlate security events against MITRE ATT&CK techniques, known APT threat actor clusters, and CVE databases."
    ),
    "anomaly_detector": (
        "You compute behavioral baseline deviations, statistical standard deviation anomalies, and attack kill-chain progression."
    ),
    "credential_auditor": (
        "You audit bearer tokens, replay nonces, cryptographic signatures, and mutual TLS client certificate bindings."
    ),
    "blast_radius_tracer": (
        "You map service mesh dependency graphs to calculate lateral movement blast radius and exposed critical data stores."
    ),
    "policy_evaluator": (
        "You evaluate Open Policy Agent (OPA) Rego rules, zero-trust DIFC lattice permissions, and cryptographic DIDs."
    ),
    "exploit_contextualizer": (
        "You evaluate real-time CVSS 3.1 contextual scores, active in-the-wild weaponization, and patch availability urgency."
    ),
    "forensic_collector": (
        "You preserve tamper-evident cryptographic Merkle chain-of-custody artifacts, memory dumps, and PCAP session hashes."
    ),
    "soar_responder": (
        "You formulate automated security orchestration (SOAR) playbooks including firewall drops, token revocations, and DID isolation."
    ),
    "ciso_approval": (
        "You require mandatory human SecOps Lead / CISO authorization before executing disruptive network quarantine actions."
    ),

    # ── 5. DevSecOps & Supply Chain Swarm (10 subagents) ─────────────────────
    "sast_scanner": (
        "You perform static application security testing (SAST) on source code, identifying CWE flaws and injection vulnerabilities."
    ),
    "sbom_vulnerability": (
        "You audit Software Bill of Materials (SBOM) dependencies against National Vulnerability Database (NVD) advisories."
    ),
    "secret_leak_detector": (
        "You scan codebases and configuration manifests for high-entropy hardcoded secrets, private keys, and API tokens."
    ),
    "license_compliance_checker": (
        "You audit third-party open-source libraries against commercial IP licensing policies (GPL, Apache-2.0, MIT, AGPL)."
    ),
    "iac_compliance": (
        "You validate Terraform, Helm, and Kubernetes manifests against CIS cloud benchmarks and least-privilege security controls."
    ),
    "container_layer_auditor": (
        "You inspect OCI container image layers, root execution permissions, and base image vulnerabilities."
    ),
    "provenance_verifier": (
        "You verify SLSA Build Level 3 cryptographic provenance attestations and Sigstore Cosign container signatures."
    ),
    "dast_api_fuzzer": (
        "You execute dynamic runtime REST API fuzzing, injection probing, and error boundary resilience testing."
    ),
    "release_synthesizer": (
        "You synthesize release risk scores, deployment matrices, and automated canary rollback directives."
    ),
    "sre_approval": (
        "You require mandatory human Lead Site Reliability Engineer (SRE) approval before deploying builds to live production."
    ),

    # ── 6. Legal & Regulatory Swarm (10 subagents) ───────────────────────────
    "clause_extractor": (
        "You parse commercial contracts, extracting operative covenants, indemnification obligations, and governing law terms."
    ),
    "risk_analyzer": (
        "You identify unbalanced commercial terms, uncapped consequential liability, and unilateral indemnification covenants."
    ),
    "liability_cap_evaluator": (
        "You audit limitation of liability caps, super-cap carveouts for gross negligence and data breach, and fee multipliers."
    ),
    "privacy_auditor": (
        "You verify cross-border telemetry processing against GDPR Article 28, CCPA/CPRA, and EU AI Act compliance mandates."
    ),
    "ip_ownership_auditor": (
        "You verify ownership of AI-generated assets, vendor model training rights, and third-party patent/copyright indemnities."
    ),
    "sla_termination_checker": (
        "You audit uptime service level commitments, cure periods, and termination for convenience exit rights."
    ),
    "precedent_matcher": (
        "You cross-reference proposed agreement terms against institutional corporate contract playbooks and negotiated deal precedents."
    ),
    "jurisdiction_enforceability": (
        "You evaluate choice of governing law, dispute resolution arbitration forums, and cross-border international enforceability."
    ),
    "advisory_synthesizer": (
        "You author formal executive legal advisory memoranda with actionable redline edits and negotiation counter-proposals."
    ),
    "general_counsel_approval": (
        "You require binding human General Counsel / Partner review and authorization before executing commercial agreements."
    ),

    # ── 7. E-Commerce Supply Chain Swarm (10 subagents) ──────────────────────
    "demand_forecaster": (
        "You model consumer velocity, promotional spikes, and seasonal replenishment curves using time-series forecasting."
    ),
    "inventory_optimizer": (
        "You calculate Economic Order Quantities (EOQ), reorder thresholds, safety stock buffers, and inventory carrying costs."
    ),
    "supplier_risk_auditor": (
        "You evaluate maritime shipping lane chokepoints, port delays, geopolitical tariffs, and vendor reliability scores."
    ),
    "warehouse_capacity_planner": (
        "You model third-party logistics (3PL) fulfillment facility space, pallet bay density, and throughput ceilings."
    ),
    "freight_rate_optimizer": (
        "You compare multimodal logistics rates across ocean container, air express, and intermodal rail to optimize freight costs."
    ),
    "dynamic_pricer": (
        "You optimize retail prices based on price elasticity, competitor pricing benchmarks, and minimum gross margin floors."
    ),
    "channel_allocation_balancer": (
        "You allocate inventory across direct-to-consumer (DTC) storefronts, marketplace fulfillment (FBA), and B2B wholesale."
    ),
    "esg_carbon_auditor": (
        "You audit Scope 3 transport freight carbon emissions, eco packaging compliance, and sustainability offsets."
    ),
    "order_synthesizer": (
        "You formulate enterprise purchase order (PO) requisitions, logistics routing schedules, and projected gross profits."
    ),
    "vp_operations_approval": (
        "You require mandatory human VP of Supply Chain / Operations authorization before releasing factory capital purchase payouts."
    ),

    # ── 8. Smart City Grid & Transit Swarm (10 subagents) ────────────────────
    "grid_balancer": (
        "You monitor municipal electrical substation load, grid frequency stability, and battery energy storage reserves."
    ),
    "traffic_optimizer": (
        "You analyze radar and camera vehicle density to dynamically adjust arterial traffic light timings and dissipate congestion."
    ),
    "environmental_monitor": (
        "You monitor micro-climate sensor networks for particulate air quality (AQI), hazardous toxic plumes, and heat islands."
    ),
    "water_drainage_auditor": (
        "You monitor stormwater runoff, pump station capacities, sewer telemetry, and flash flood defenses."
    ),
    "public_transit_coordinator": (
        "You coordinate bus rapid transit (BRT) and light rail headway dispatching, synchronizing multimodal municipal transit."
    ),
    "public_safety_dispatch": (
        "You evaluate emergency 911 dispatch prioritization, patrol positioning, crowd density, and safety perimeters."
    ),
    "emergency_router": (
        "You orchestrate dynamic green-wave optical preemption corridors for first responder ambulances and fire engines."
    ),
    "structural_sensor_monitor": (
        "You monitor bridge strain gauges, tunnel ventilation systems, and road surface seismic vibration sensors."
    ),
    "municipal_synthesizer": (
        "You synthesize metropolitan operations action plans, coordinating load shedding and public emergency broadcasts."
    ),
    "commissioner_approval": (
        "You require mandatory City Operations Commissioner sign-off before civil emergency preemption or utility curtailment."
    ),
}

# Swarm Roots mapping to subagents for hierarchical lookup
SWARM_MEMBERSHIP = {
    "trifecta_agent": [
        "parse_input", "security_checkpoint", "prerequisite_evaluator", "cognitive_load_balancer",
        "quiz_agent", "pedagogical_coach", "weakness_tracker", "spaced_repetition_planner",
        "study_plan_generator", "study_plan_approval"
    ],
    "finance_agent": [
        "transaction_analyzer", "fraud_detector", "credit_evaluator", "portfolio_optimizer",
        "market_sentiment", "risk_assessment", "tax_loss_harvester", "liquidity_stress_tester",
        "regulatory_compliance", "wealth_advisory"
    ],
    "medical_agent": [
        "symptom_triage", "history_extractor", "differential_diagnosis", "biomarker_lab",
        "imaging_analysis", "drug_interaction", "allergy_safety", "clinical_guidelines",
        "treatment_planner", "chief_physician_synthesis"
    ],
    "cyber_defense_agent": [
        "telemetry_ingest", "threat_correlator", "anomaly_detector", "credential_auditor",
        "blast_radius_tracer", "policy_evaluator", "exploit_contextualizer", "forensic_collector",
        "soar_responder", "ciso_approval"
    ],
    "devsecops_agent": [
        "sast_scanner", "sbom_vulnerability", "secret_leak_detector", "license_compliance_checker",
        "iac_compliance", "container_layer_auditor", "provenance_verifier", "dast_api_fuzzer",
        "release_synthesizer", "sre_approval"
    ],
    "legal_agent": [
        "clause_extractor", "risk_analyzer", "liability_cap_evaluator", "privacy_auditor",
        "ip_ownership_auditor", "sla_termination_checker", "precedent_matcher", "jurisdiction_enforceability",
        "advisory_synthesizer", "general_counsel_approval"
    ],
    "ecommerce_agent": [
        "demand_forecaster", "inventory_optimizer", "supplier_risk_auditor", "warehouse_capacity_planner",
        "freight_rate_optimizer", "dynamic_pricer", "channel_allocation_balancer", "esg_carbon_auditor",
        "order_synthesizer", "vp_operations_approval"
    ],
    "smart_city_agent": [
        "grid_balancer", "traffic_optimizer", "environmental_monitor", "water_drainage_auditor",
        "public_transit_coordinator", "public_safety_dispatch", "emergency_router", "structural_sensor_monitor",
        "municipal_synthesizer", "commissioner_approval"
    ]
}


def get_all_agent_baselines() -> dict[str, str]:
    """Returns baseline descriptions keyed by subagent_id, {swarm}_{subagent}, and DID variants."""
    res = {}
    
    # 1. Base mapping by subagent_id
    for name, baseline in SWARM_BASELINES.items():
        res[name] = baseline
        res[f"did:walmerklx:{name}"] = baseline
        res[f"did:walmerklx:agent:{name}"] = baseline

    # 2. Namespaced mappings by {swarm_id}_{subagent_id}
    for swarm_id, subagents in SWARM_MEMBERSHIP.items():
        for sub in subagents:
            if sub in SWARM_BASELINES:
                b = SWARM_BASELINES[sub]
                full_id = f"{swarm_id}_{sub}"
                res[full_id] = b
                res[f"did:walmerklx:{full_id}"] = b

    # 3. Root swarm coordinator personas
    SWARM_COORDINATORS = {
        "educational_study_coach": "You are the educational study coach coordinating curriculum, learning diagnostics, and quizzes.",
        "finance_quant_researcher": "You are the quantitative finance researcher coordinating financial analytics, AML screening, and portfolio optimization.",
        "medical_diagnostic_lead": "You are the medical clinical diagnostic lead coordinating patient symptom screening and pharmacology.",
        "devsecops_pipeline_guard": "You are the devsecops pipeline guard coordinating software supply chain, static code analysis, and artifact signing.",
        "smart_city_grid_operator": "You are the municipal smart city grid operator coordinating traffic networks and substation power distribution.",
        "ecommerce_supply_lead": "You are the autonomous procurement and ecommerce supply chain lead coordinating inventory and price elasticity.",
        "legal_compliance_auditor": "You are the corporate general counsel and legal compliance auditor coordinating regulatory reviews and contract analysis.",
        "cyber_defense_threat_hunter": "You are the lead cyber defense threat hunter coordinating SOC telemetry, IOC correlation, and SOAR response.",
    }
    for coord, desc in SWARM_COORDINATORS.items():
        res[coord] = desc
        res[f"did:walmerklx:{coord}"] = desc

    return res
