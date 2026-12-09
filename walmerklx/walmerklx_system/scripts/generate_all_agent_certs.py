"""
Walmerklx — Comprehensive Multi-Agent PKI & mTLS Certificate Generator
=======================================================================

Generates and updates cryptographic identities, DIDs, private keys, and
X.509 certificates for all 8 agent swarms, 80 subagents, and sidecar nodes
in the Walmerklx Zero-Trust Mesh.
"""

from __future__ import annotations

import os
import sys
import json
import hashlib
import datetime
from pathlib import Path

# Setup paths
_HERE = Path(__file__).resolve().parent
_PROJECT_ROOT = _HERE.parent
_MESH_SRC = _PROJECT_ROOT / "Mesh" / "src"
_CERTS_DIR = _PROJECT_ROOT / "certs"

if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))
if str(_MESH_SRC) not in sys.path:
    sys.path.insert(0, str(_MESH_SRC))

from mesh.cert_manager import CertManager
from mesh.identity import IdentityManager, _safe_dirname
from cryptography import x509
from cryptography.hazmat.primitives import hashes


# Complete catalog of all 8 Swarms and 80 Subagents (10 subagents per swarm)
SWARM_DEFINITIONS = {
    "trifecta_agent": {
        "display_name": "Trifecta Educational Swarm",
        "aliases": ["Trifecta_Agent"],
        "subagents": [
            {"id": "parse_input", "name": "Input Parser Agent", "role": "Extracts learning topic, difficulty level, and user intent"},
            {"id": "security_checkpoint", "name": "Security & Presidio Guardrail", "role": "Anonymizes PII (SSN, Email, Phone) & checks prompt injections with HITL"},
            {"id": "prerequisite_evaluator", "name": "Prerequisite Knowledge Diagnostic", "role": "Evaluates foundational knowledge and conceptual readiness gaps"},
            {"id": "cognitive_load_balancer", "name": "Cognitive Load Balancer", "role": "Calibrates working memory strain, instructional pacing, and chunking"},
            {"id": "quiz_agent", "name": "Interactive Quiz Evaluator", "role": "Delivers multiple-choice questions, grades answers, and gives instant coaching"},
            {"id": "pedagogical_coach", "name": "Socratic Pedagogical Coach", "role": "Provides constructive conceptual feedback and remediation tips"},
            {"id": "weakness_tracker", "name": "Weakness Analytics Agent", "role": "Calculates subtopic mastery scores and generates priority vectors"},
            {"id": "spaced_repetition_planner", "name": "Spaced Repetition Scheduler", "role": "Computes Ebbinghaus decay intervals and recall milestones"},
            {"id": "study_plan_generator", "name": "Curriculum Planner & Synthesizer", "role": "Generates personalized 7-day curriculum and milestone benchmarks"},
            {"id": "study_plan_approval", "name": "Certified Curriculum Tutor Sign-Off HITL", "role": "Mandatory human educator sign-off before curriculum certification"},
        ]
    },
    "finance_agent": {
        "display_name": "Finance Quantitative Swarm",
        "aliases": [],
        "subagents": [
            {"id": "transaction_analyzer", "name": "Ledger & Transaction Auditor", "role": "Parses asset allocations, cash flow statements, and trade ledgers"},
            {"id": "fraud_detector", "name": "AML & Anomaly Detector", "role": "Evaluates offshore transaction velocity, suspicious transfers, and risk score"},
            {"id": "credit_evaluator", "name": "Balance Sheet Solvency & Leverage Assessor", "role": "Evaluates solvency ratio, debt coverage, and margin credit authorization"},
            {"id": "portfolio_optimizer", "name": "MPT & Sharpe Optimizer", "role": "Maximizes Sharpe ratio, recommends asset rebalancing weights"},
            {"id": "market_sentiment", "name": "Macro Sentiment Forecaster", "role": "Assesses macroeconomic trends, sector outlooks, and VIX regime"},
            {"id": "risk_assessment", "name": "VaR & Stress-Testing Agent", "role": "Calculates 95% Daily Value-at-Risk and historical crisis drawdown simulations"},
            {"id": "tax_loss_harvester", "name": "Tax-Alpha & Capital Loss Harvester", "role": "Identifies tax-lot loss harvesting opportunities and wash-sale replacements"},
            {"id": "liquidity_stress_tester", "name": "Redemption Shock & Runway Tester", "role": "Simulates liquidity freeze scenarios and collateral haircut resilience"},
            {"id": "regulatory_compliance", "name": "SEC/FINRA Compliance Auditor", "role": "Verifies Reg BI fiduciary duty, KYC guidelines, and suitability rules"},
            {"id": "wealth_advisory", "name": "Executive Wealth Advisor & HITL", "role": "Synthesizes advisory plan and requires client sign-off authorization"},
        ]
    },
    "medical_agent": {
        "display_name": "Medical Diagnostic Swarm",
        "aliases": [],
        "subagents": [
            {"id": "symptom_triage", "name": "Emergency Acuity Triage", "role": "Scores Emergency Severity Index (ESI 1-5) and red-flag symptom screening"},
            {"id": "history_extractor", "name": "EHR Medical History Extractor", "role": "Extracts past conditions, metabolic risks, and family hereditary history"},
            {"id": "differential_diagnosis", "name": "Differential Diagnosis Engine", "role": "Computes ranked differential diagnoses with ICD-10 codes and probabilities"},
            {"id": "biomarker_lab", "name": "Biomarker & Lab Analyst", "role": "Audits cardiac enzymes (Troponin), renal function, and metabolic labs"},
            {"id": "imaging_analysis", "name": "Radiology & Scan Interpreter", "role": "Analyzes X-Ray and imaging findings for structural cardiopulmonary anomalies"},
            {"id": "drug_interaction", "name": "Pharmacology & CYP450 Engine", "role": "Cross-references contraindications and CYP enzyme metabolism conflicts"},
            {"id": "allergy_safety", "name": "Hypersensitivity Safety Gate", "role": "Screens beta-lactam, sulfa, and drug allergens for patient safety"},
            {"id": "clinical_guidelines", "name": "Evidence-Based Guideline Matcher", "role": "Matches clinical presentation with AHA/ACC & NICE clinical pathways"},
            {"id": "treatment_planner", "name": "Multidisciplinary Care Planner", "role": "Constructs pharmacotherapy dosages, nursing telemetry, and monitoring orders"},
            {"id": "chief_physician_synthesis", "name": "Chief Physician Attending & HITL", "role": "Synthesizes final diagnosis and requires mandatory doctor sign-off"},
        ]
    },
    "cyber_defense_agent": {
        "display_name": "Cyber Defense & SIEM Swarm",
        "aliases": [],
        "subagents": [
            {"id": "telemetry_ingest", "name": "SIEM & Telemetry Ingestion Agent", "role": "Normalizes network events, parses protocols, extracts indicators of compromise"},
            {"id": "threat_correlator", "name": "MITRE ATT&CK & Intel Correlator", "role": "Cross-references threat actor signatures, CVE vulnerabilities, and APT patterns"},
            {"id": "anomaly_detector", "name": "Behavioral Deviation Detector", "role": "Calculates statistical anomaly standard deviations and identifies kill-chain phase"},
            {"id": "credential_auditor", "name": "Token Replay & mTLS Credential Auditor", "role": "Audits bearer tokens, replay nonce signatures, and client certificate bindings"},
            {"id": "blast_radius_tracer", "name": "Blast Radius & Service Mesh Tracer", "role": "Traces downstream mesh reachability and critical data asset exposure"},
            {"id": "policy_evaluator", "name": "Zero-Trust OPA Mesh Evaluator", "role": "Enforces cryptographic DID identity rules and evaluates Rego policy compliance"},
            {"id": "exploit_contextualizer", "name": "CVSS 3.1 & Exploit Contextualizer", "role": "Assesses real-time CVSS scores and active in-the-wild weaponization status"},
            {"id": "forensic_collector", "name": "Cryptographic Forensic Evidence Collector", "role": "Preserves tamper-evident Merkle hash chain-of-custody artifacts"},
            {"id": "soar_responder", "name": "SOAR Containment Planner", "role": "Formulates firewall packet drops, token revocation, and DID quarantine actions"},
            {"id": "ciso_approval", "name": "SecOps Lead & CISO Sign-Off HITL", "role": "Mandatory human security officer approval before executing network quarantine"},
        ]
    },
    "devsecops_agent": {
        "display_name": "DevSecOps & Supply Chain Swarm",
        "aliases": [],
        "subagents": [
            {"id": "sast_scanner", "name": "SAST & Code Syntax Scanner", "role": "Performs static application code analysis and checks syntax rules"},
            {"id": "sbom_vulnerability", "name": "SBOM & CVE Dependency Auditor", "role": "Audits Software Bill of Materials (SBOM) and open-source vulnerabilities"},
            {"id": "secret_leak_detector", "name": "High-Entropy Secret Leak Detector", "role": "Scans repository and env configs for hardcoded credentials and certificates"},
            {"id": "license_compliance_checker", "name": "Open-Source License Auditor", "role": "Validates third-party software licenses against commercial use standards"},
            {"id": "iac_compliance", "name": "IaC & Kubernetes Posture Checker", "role": "Validates Terraform and K8s manifests against CIS benchmark rules"},
            {"id": "container_layer_auditor", "name": "OCI Container Layer Auditor", "role": "Inspects container image layers, UID permissions, and base image provenance"},
            {"id": "provenance_verifier", "name": "SLSA Provenance & Cosign Verifier", "role": "Verifies cryptographic builder provenance attestations and image signatures"},
            {"id": "dast_api_fuzzer", "name": "DAST Dynamic API Fuzzer", "role": "Executes dynamic HTTP/REST fuzzing and runtime exception resilience tests"},
            {"id": "release_synthesizer", "name": "Deployment Matrix Synthesizer", "role": "Constructs release risk scores and automated blue/green rollback directives"},
            {"id": "sre_approval", "name": "Lead SRE Production Gate HITL", "role": "Requires human SRE approval before promoting container build to live production"},
        ]
    },
    "legal_agent": {
        "display_name": "Legal & AI Regulatory Swarm",
        "aliases": [],
        "subagents": [
            {"id": "clause_extractor", "name": "Contract Clause Extractor", "role": "Parses agreement structure, data rights, indemnities, and governing law"},
            {"id": "risk_analyzer", "name": "Liability & Exposure Analyzer", "role": "Calculates uncapped liability risks and spots unfavorable unilateral covenants"},
            {"id": "liability_cap_evaluator", "name": "Liability Cap & Super-Cap Evaluator", "role": "Audits aggregate liability limits, gross negligence carveouts, and super-caps"},
            {"id": "privacy_auditor", "name": "GDPR, CCPA & AI Act Auditor", "role": "Audits cross-border telemetry against EU AI Act & GDPR Article 28"},
            {"id": "ip_ownership_auditor", "name": "IP Ownership & Model Rights Auditor", "role": "Verifies ownership of AI-generated assets and vendor model training licenses"},
            {"id": "sla_termination_checker", "name": "SLA & Termination Rights Checker", "role": "Audits service uptime commitments, cure periods, and convenience exit clauses"},
            {"id": "precedent_matcher", "name": "Corporate Precedent Matcher", "role": "Compares clauses to enterprise legal playbook and past negotiated contracts"},
            {"id": "jurisdiction_enforceability", "name": "Jurisdiction & Enforceability Evaluator", "role": "Assesses governing law, arbitration venues, and cross-border enforceability"},
            {"id": "advisory_synthesizer", "name": "Legal Memorandum Synthesizer", "role": "Formulates formal legal opinion and negotiation counter-proposals"},
            {"id": "general_counsel_approval", "name": "General Counsel Sign-Off HITL", "role": "Mandatory legal counsel approval before signing or counterparty transmission"},
        ]
    },
    "ecommerce_agent": {
        "display_name": "E-Commerce Supply Chain Swarm",
        "aliases": [],
        "subagents": [
            {"id": "demand_forecaster", "name": "Seasonal Demand Forecaster", "role": "Forecasts SKU consumer velocity, seasonal surge spikes, and growth trends"},
            {"id": "inventory_optimizer", "name": "Economic Order Quantity Optimizer", "role": "Computes optimal reorder volume, safety stock cushions, and carrying cost"},
            {"id": "supplier_risk_auditor", "name": "Maritime & Supplier Risk Auditor", "role": "Evaluates transshipment chokepoints, port delays, and tariff volatility"},
            {"id": "warehouse_capacity_planner", "name": "3PL Warehouse Capacity Planner", "role": "Assesses fulfillment center utilization, pallet bays, and throughput ceilings"},
            {"id": "freight_rate_optimizer", "name": "Multimodal Freight Rate Optimizer", "role": "Optimizes freight carrier costs across ocean, air express, and rail"},
            {"id": "dynamic_pricer", "name": "Price Elasticity & Margin Engine", "role": "Optimizes gross margins against competitor pricing and market elasticity"},
            {"id": "channel_allocation_balancer", "name": "Omnichannel Inventory Balancer", "role": "Splits replenishment inventory across DTC, marketplace, and wholesale"},
            {"id": "esg_carbon_auditor", "name": "ESG & Scope 3 Carbon Auditor", "role": "Audits logistics transport carbon emissions and eco packaging standards"},
            {"id": "order_synthesizer", "name": "Procurement Requisition Synthesizer", "role": "Compiles multi-supplier purchase orders and projected gross profit models"},
            {"id": "vp_operations_approval", "name": "VP Operations Capital Gate HITL", "role": "Mandatory executive approval before committing capital purchase order payouts"},
        ]
    },
    "smart_city_agent": {
        "display_name": "Smart City Grid & Transit Swarm",
        "aliases": [],
        "subagents": [
            {"id": "grid_balancer", "name": "Electrical Grid & Battery Balancer", "role": "Monitors electrical grid frequency, substation strain, and battery reserves"},
            {"id": "traffic_optimizer", "name": "Traffic Flow & Congestion Dissipator", "role": "Adjusts arterial signal timings and analyzes real-time radar density"},
            {"id": "environmental_monitor", "name": "AQI & Micro-Climate Sensor Auditor", "role": "Tracks localized particulate matter, flood gauge sensors, and toxic plumes"},
            {"id": "water_drainage_auditor", "name": "Stormwater & Flood Defense Auditor", "role": "Monitors retention reservoirs, pump stations, and drainage capacity"},
            {"id": "public_transit_coordinator", "name": "Public Transit Fleet Coordinator", "role": "Coordinates bus rapid transit and light rail headway synchronization"},
            {"id": "public_safety_dispatch", "name": "Public Safety Dispatch Prioritizer", "role": "Prioritizes 911 dispatch response, patrol positioning, and crowd safety"},
            {"id": "emergency_router", "name": "First Responder Green-Wave Router", "role": "Preempts traffic lights along optimal route for arriving emergency vehicles"},
            {"id": "structural_sensor_monitor", "name": "Structural Sensor & Infrastructure Monitor", "role": "Monitors bridge strain deflection, tunnel ventilation, and road vibrations"},
            {"id": "municipal_synthesizer", "name": "Metropolitan Operations Synthesizer", "role": "Constructs coordinated utility load shifts and public warning broadcasts"},
            {"id": "commissioner_approval", "name": "City Commissioner Authorization HITL", "role": "Mandatory commissioner sign-off before arterial light preemption or broadcasts"},
        ]
    }
}

# Core Mesh Infrastructure identities
INFRASTRUCTURE_NODES = [
    {"id": "Walmerklx_Sidecar_1", "name": "Zero-Trust Sidecar Envoy Proxy 1", "type": "sidecar"},
    {"id": "Walmerklx_Interceptor", "name": "A2A Interceptor & Security Mesh Gateway", "type": "interceptor"},
    {"id": "TestAgent", "name": "CI/CD Test Runner Workload", "type": "testbed"},
]


def generate_all_certs():
    """Generates and rotates certificates for all agents, subagents, and sidecars."""
    print("=================================================================")
    print("  WALMERKLX ZERO-TRUST MESH: PKI & WORKLOAD IDENTITY GENERATOR")
    print("=================================================================")

    os.environ["WALMERKLX_CERT_TTL_MINUTES"] = "525600" # 365 days
    cm = CertManager(cert_dir=str(_CERTS_DIR))
    print(f"[OK] Shared Root CA Loaded: {_CERTS_DIR / 'ca_cert.pem'}")

    registry_entries = []

    # 1. Generate/Renew Infrastructure Nodes
    print("\n--- 1. Infrastructure & Mesh Proxy Nodes ---")
    for node in INFRASTRUCTURE_NODES:
        ident = IdentityManager(name=node["id"], cert_manager=cm, cert_dir=str(_CERTS_DIR))
        # Ensure fresh validity
        if not cm.verify_cert(ident.cert_pem):
            ident.rotate_credentials()

        cert_obj = x509.load_pem_x509_certificate(ident.cert_pem.encode("utf-8"))
        fp = cert_obj.fingerprint(hashes.SHA256()).hex()

        meta = {
            "node_id": node["id"],
            "name": node["name"],
            "type": node["type"],
            "did": ident.did,
            "directory": f"certs/{_safe_dirname(node['id'])}",
            "cert_fingerprint_sha256": fp,
            "serial_number": str(cert_obj.serial_number),
            "not_before": cert_obj.not_valid_before_utc.isoformat(),
            "not_after": cert_obj.not_valid_after_utc.isoformat(),
            "valid": True
        }

        # Save metadata.json inside the agent directory
        agent_dir = _CERTS_DIR / _safe_dirname(node["id"])
        with open(agent_dir / "metadata.json", "w") as f:
            json.dump(meta, f, indent=2)

        registry_entries.append(meta)
        print(f"  [OK] {node['id']:<25} | DID: {ident.did} | Valid until: {cert_obj.not_valid_after_utc.date()}")

    # 2. Generate/Renew All 8 Swarms (Root Agents)
    print("\n--- 2. Swarm Root Identities (8 Swarms) ---")
    for swarm_id, swarm_info in SWARM_DEFINITIONS.items():
        ident = IdentityManager(name=swarm_id, cert_manager=cm, cert_dir=str(_CERTS_DIR))
        if not cm.verify_cert(ident.cert_pem):
            ident.rotate_credentials()

        cert_obj = x509.load_pem_x509_certificate(ident.cert_pem.encode("utf-8"))
        fp = cert_obj.fingerprint(hashes.SHA256()).hex()

        meta = {
            "node_id": swarm_id,
            "name": swarm_info["display_name"],
            "type": "swarm_root",
            "swarm_id": swarm_id,
            "subagent_count": len(swarm_info["subagents"]),
            "did": ident.did,
            "directory": f"certs/{_safe_dirname(swarm_id)}",
            "cert_fingerprint_sha256": fp,
            "serial_number": str(cert_obj.serial_number),
            "not_before": cert_obj.not_valid_before_utc.isoformat(),
            "not_after": cert_obj.not_valid_after_utc.isoformat(),
            "valid": True
        }

        agent_dir = _CERTS_DIR / _safe_dirname(swarm_id)
        with open(agent_dir / "metadata.json", "w") as f:
            json.dump(meta, f, indent=2)

        registry_entries.append(meta)
        print(f"  [OK] {swarm_id:<25} | DID: {ident.did} | Valid until: {cert_obj.not_valid_after_utc.date()}")

        # Also support legacy alias if defined (e.g. Trifecta_Agent)
        for alias in swarm_info.get("aliases", []):
            if not isinstance(alias, str):
                continue
            alias_ident = IdentityManager(name=alias, cert_manager=cm, cert_dir=str(_CERTS_DIR))
            if not cm.verify_cert(alias_ident.cert_pem):
                alias_ident.rotate_credentials()
            alias_cert = x509.load_pem_x509_certificate(alias_ident.cert_pem.encode("utf-8"))
            alias_meta = {
                "node_id": alias,
                "name": f"{swarm_info['display_name']} (Legacy Alias)",
                "type": "swarm_root_alias",
                "swarm_id": swarm_id,
                "did": alias_ident.did,
                "directory": f"certs/{_safe_dirname(alias)}",
                "cert_fingerprint_sha256": alias_cert.fingerprint(hashes.SHA256()).hex(),
                "serial_number": str(alias_cert.serial_number),
                "not_before": alias_cert.not_valid_before_utc.isoformat(),
                "not_after": alias_cert.not_valid_after_utc.isoformat(),
                "valid": True
            }
            with open(_CERTS_DIR / _safe_dirname(alias) / "metadata.json", "w") as f:
                json.dump(alias_meta, f, indent=2)
            registry_entries.append(alias_meta)

    # 3. Generate Workload Credentials for all 80 Subagents
    print("\n--- 3. Individual Subagent Workload Identities (80 Subagents) ---")
    for swarm_id, swarm_info in SWARM_DEFINITIONS.items():
        print(f"\n  • Swarm: {swarm_info['display_name']} ({len(swarm_info['subagents'])} subagents)")
        for sub in swarm_info["subagents"]:
            subagent_full_id = f"{swarm_id}_{sub['id']}"
            ident = IdentityManager(name=subagent_full_id, cert_manager=cm, cert_dir=str(_CERTS_DIR))
            if not cm.verify_cert(ident.cert_pem):
                ident.rotate_credentials()

            cert_obj = x509.load_pem_x509_certificate(ident.cert_pem.encode("utf-8"))
            fp = cert_obj.fingerprint(hashes.SHA256()).hex()

            meta = {
                "node_id": subagent_full_id,
                "subagent_id": sub["id"],
                "name": sub["name"],
                "role": sub["role"],
                "swarm_id": swarm_id,
                "type": "subagent_workload",
                "did": ident.did,
                "directory": f"certs/{_safe_dirname(subagent_full_id)}",
                "cert_fingerprint_sha256": fp,
                "serial_number": str(cert_obj.serial_number),
                "not_before": cert_obj.not_valid_before_utc.isoformat(),
                "not_after": cert_obj.not_valid_after_utc.isoformat(),
                "valid": True
            }

            sub_dir = _CERTS_DIR / _safe_dirname(subagent_full_id)
            with open(sub_dir / "metadata.json", "w") as f:
                json.dump(meta, f, indent=2)

            registry_entries.append(meta)
            print(f"    [OK] {sub['id']:<26} | DID: {ident.did}")

    # 4. Write master registry.json
    registry_file = _CERTS_DIR / "registry.json"
    summary_data = {
        "ca_subject": "Walmerklx Local CA",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_identities": len(registry_entries),
        "total_swarms": len(SWARM_DEFINITIONS),
        "total_subagents": sum(len(s["subagents"]) for s in SWARM_DEFINITIONS.values()),
        "identities": registry_entries
    }
    with open(registry_file, "w") as f:
        json.dump(summary_data, f, indent=2)

    # 5. Write clean README.md documentation in certs/
    readme_file = _CERTS_DIR / "README.md"
    readme_content = f"""# Walmerklx Zero-Trust Mesh Certificate Authority & Identity Registry

This directory contains the root Certificate Authority (CA) and cryptographic workload identities (mTLS X.509 SVIDs, RSA-2048 keypairs, and W3C DIDs) for all agents and subagents in the Walmerklx multi-agent mesh.

## PKI Hierarchy
- **Root CA**: [`ca_cert.pem`](file:///{str(_CERTS_DIR / 'ca_cert.pem').replace(os.sep, '/')}) (RSA 4096-bit, Self-Signed)
- **Private Key**: `ca_key.pem`
- **Total Workload Identities**: {len(registry_entries)}
  - 8 Swarm Roots (`trifecta_agent`, `finance_agent`, `medical_agent`, `cyber_defense_agent`, `devsecops_agent`, `legal_agent`, `ecommerce_agent`, `smart_city_agent`)
  - 80 Subagent Workloads
  - 3 Mesh Infrastructure & Proxy Nodes (`Walmerklx_Sidecar_1`, `Walmerklx_Interceptor`, `TestAgent`)

## Directory Layout
Each workload identity folder contains:
- `did.txt`: Persistent Decentralized Identifier (`did:walmerklx:<hex>`)
- `agent_key.pem`: RSA-2048 private key in PEM format
- `agent_cert.pem`: X.509 certificate signed by Walmerklx Local CA
- `metadata.json`: Workload metadata, role description, and SHA-256 certificate fingerprint

## Verification & Auto-Renewal
All certificates are issued with 365-day validity and automatically renew upon expiration when loaded through `IdentityManager` in `Mesh/src/mesh/identity.py`.

To regenerate or verify all certificates at any time, run:
```bash
python scripts/generate_all_agent_certs.py
```
"""
    with open(readme_file, "w") as f:
        f.write(readme_content)

    print("\n=================================================================")
    print(f"  [SUCCESS] Successfully generated and verified {len(registry_entries)} certificates!")
    print(f"  Registry manifest saved to: {registry_file}")
    print(f"  Documentation saved to:     {readme_file}")
    print("=================================================================\n")


if __name__ == "__main__":
    generate_all_certs()
