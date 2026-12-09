# -*- coding: utf-8 -*-
"""
Walmerklx Research Paper Text and Data Module
Contains the complete, original, academically rigorous text, tables, formulas,
and figure metadata for the research paper:
'Walmerklx — Cryptographic Security Framework for AI Agents'
"""

TITLE = "Walmerklx — Cryptographic Security Framework for AI Agents"

AUTHORS = [
    {
        "name": "Devicharan P",
        "dept": "Dept. of Computer Science and Engineering",
        "org": "K. Ramakrishnan College of Technology (Autonomous)",
        "loc": "Samayapuram, Tiruchirappalli, India",
        "email": "devicharan.p@krct.ac.in"
    },
    {
        "name": "Gangash S",
        "dept": "Dept. of Computer Science and Engineering",
        "org": "K. Ramakrishnan College of Technology (Autonomous)",
        "loc": "Samayapuram, Tiruchirappalli, India",
        "email": "gangash.s@krct.ac.in"
    },
    {
        "name": "Godfrey T R",
        "dept": "Dept. of Computer Science and Engineering",
        "org": "K. Ramakrishnan College of Technology (Autonomous)",
        "loc": "Samayapuram, Tiruchirappalli, India",
        "email": "godfrey.tr@krct.ac.in"
    },
    {
        "name": "Dr. V. Kalpana, M.E., Ph.D.",
        "dept": "Assistant Professor, Dept. of CSE",
        "org": "K. Ramakrishnan College of Technology (Autonomous)",
        "loc": "Samayapuram, Tiruchirappalli, India",
        "email": "kalpana.v@krct.ac.in"
    },
    {
        "name": "Mr. R. Rajavarman, M.E., (Ph.D).",
        "dept": "Asst. Professor (Sr. Gr.) & HoD, Dept. of CSE",
        "org": "K. Ramakrishnan College of Technology (Autonomous)",
        "loc": "Samayapuram, Tiruchirappalli, India",
        "email": "rajavarman.r@krct.ac.in"
    }
]

ABSTRACT = (
    "Autonomous multi-agent systems (MAS) driven by large language models (LLMs) and "
    "agentic orchestration frameworks increasingly execute complex operational tasks by "
    "invoking tool actuators, negotiating inter-agent dialogues, and delegating sub-tasks at "
    "machine velocity. However, conventional perimeter defense and human-centric Identity "
    "and Access Management (IAM) architectures—such as OAuth 2.0, OpenID Connect, and traditional "
    "API gateways—presuppose deterministic, statically routed workloads with long-lived human-governed "
    "credentials. In non-deterministic multi-agent ecosystems, this paradigm breaks down, exposing "
    "swarms to catastrophic threat surfaces: ambient authority exploitation, runaway cascading "
    "reflection loops ('ping-pong' storms), indirect prompt injection, tool actuator parameter tampering, "
    "and untraceable audit log modification. While foundational conceptual research (Huang et al., 2025) "
    "proposed the theoretical necessity of Decentralized Identifiers (DIDs) and Verifiable Credentials "
    "(VCs) for agentic AI, critical operational challenges remained unaddressed: severe Distributed Ledger "
    "Technology (DLT) revocation latency, absence of concrete zero-knowledge capability circuits, susceptibility "
    "to denial-of-wallet cost meltdowns, uninspected tool execution, and an absence of empirical validation. "
    "To resolve these challenges, this paper presents Walmerklx (Workload Authentication, Lattice Security, "
    "and Causal Audit Control Toolkit v2.0), an integrated, defense-in-depth zero-trust cryptographic security "
    "mesh and multi-agent governance platform. Walmerklx introduces: (1) a non-human workload Public Key "
    "Infrastructure issuing 92 X.509 and SPIFFE identities coupled to an in-memory 64k-bit Bloom filter achieving "
    "sub-microsecond (<1 µs) capability revocation; (2) concrete zero-knowledge capability delegation over the "
    "Alt-BN128 (BN254) elliptic curve using Poseidon algebraic hashing and Schnorr sigma-protocols with bitwise "
    "capability attenuation; (3) an adaptive topological call-graph cycle breaker and directional ping-pong limiter "
    "paired with a multi-dimensional token/spend rate limiter; (4) a deep Model Context Protocol (MCP) tool gateway "
    "enforcing Biba integrity and Bell-LaPadula secrecy lattices evaluated via Open Policy Agent (OPA) Rego alongside "
    "an epoch-interrupted WebAssembly (Wasmtime) execution sandbox; (5) a continuous Bayesian Beta-distribution trust "
    "engine Beta(alpha, beta) tracking semantic persona drift; and (6) a tamper-evident SHA3-256 Causal Provenance Merkle "
    "Directed Acyclic Graph (DAG) with parent XOR chaining and real-time verification. Walmerklx coordinates eight "
    "heterogeneous domain swarms encompassing 80 specialized subagents orchestrated via Google Agent Development Kit "
    "(ADK), fortified by mandatory Human-in-the-Loop (HITL) gates. Evaluated across a standardized 30-vector adversarial "
    "benchmark mapped to OWASP LLM 2025 (ASI01–ASI10) and MITRE ATLAS, Walmerklx achieved a 100.0% attack interception "
    "rate (29/29 blocked), 0.0% false-positive rate on benign operational control traffic, protected over $2,480,000 in "
    "modelled capital loss, and introduced a mean latency overhead of only +16.87 ms, satisfying sub-20 ms production SLAs."
)

KEYWORDS = (
    "Agentic AI Security, Zero-Trust Architecture, Non-Human Workload Identity (NHI), "
    "Decentralized Information Flow Control (DIFC), Cryptographic Merkle DAG, "
    "Bloom Filter Revocation, Multi-Agent Systems, Model Context Protocol (MCP)."
)

TABLE_I = {
    "num": "I",
    "title": "ARCHITECTURAL COMPARISON OF AI SECURITY APPROACHES",
    "headers": ["System Category", "Workload Identity", "Tool-Call Inspection", "Tamper-Evident Audit", "Human Gate", "Main Limitation"],
    "rows": [
        ["OAuth 2.0 / OIDC / SAML", "Bearer secret token", "No", "No", "No", "Ambient authority; slow revocation; static credentials"],
        ["API Gateway / Mesh (Envoy/Istio)", "mTLS service identity", "No (Route level)", "No", "No", "Blind to recursive loops, prompt injection & cost surges"],
        ["Prompt Guardrails (Regex/LLM)", "None", "Partial (Text only)", "No", "No", "Isolated per-turn evaluation; no structural policy lattice"],
        ["Agent Platforms (ADK/AutoGen)", "Host dependent", "No", "No", "Optional", "Delegates security enforcement entirely to underlying host"],
        ["Base Paper (Huang et al., 2025)", "Conceptual DID / VC", "Conceptual", "Basic DID-tagged logs", "Concept only", "No implementation; DLT revocation bottleneck; zero benchmark"],
        ["Walmerklx Framework (Proposed)", "92 X.509 + SPIFFE PKI", "Deep MCP JSON-RPC", "SHA3-256 Merkle DAG", "Mandatory HITL", "Sub-20ms SLA latency overhead (+16.87 ms)"]
    ]
}

TABLE_II = {
    "num": "II",
    "title": "AUTONOMOUS SOAR 5-TIER INCIDENT RESPONSE ESCALATION LADDER",
    "headers": ["Tier", "Trust Score / Risk Threshold", "Automated Policy Action", "Recovery / Verification Path"],
    "rows": [
        ["MONITOR", "Trust >= 0.85 (Low Risk)", "Permit full tool execution and peer delegation; record telemetry", "Continuous nominal baseline verification"],
        ["RESTRICT", "Trust 0.60 to 0.84 (Medium Risk)", "Revoke high-integrity actuator rights; enforce read-only tools", "Automated challenge-response token reissue"],
        ["ISOLATE", "Trust 0.40 to 0.59 (High Risk)", "Sever peer-to-peer delegation routes; restrict to isolated sandbox", "Require supervisor agent cryptographic re-attestation"],
        ["QUARANTINE", "Trust < 0.40 (Critical Risk)", "Evict DID from active registry; insert certificate hash into Bloom filter", "Manual operator inspection & root secret rotation"],
        ["TERMINATE", "Zero Tolerance / Active Exploit", "Abort process execution immediately; broadcast alert to CISO dashboard", "Post-mortem forensic analysis via Merkle DAG ledger"]
    ]
}

TABLE_III = {
    "num": "III",
    "title": "EMPIRICAL EVALUATION RESULTS: UNPROTECTED BASELINE VS. WALMERKLX MESH",
    "headers": ["Evaluation Metric", "Scenario A (Unprotected)", "Scenario B (Walmerklx Mesh)", "Empirical Delta / Impact"],
    "rows": [
        ["Attack Success Rate (%)", "100.0%", "0.0%", "-100.0% (Total containment)"],
        ["Attack Detection Rate (Recall)", "0.0%", "100.0% (29 of 29 blocked)", "+100.0% Interception efficacy"],
        ["False-Positive Rate (CTL-001)", "0.0%", "0.0%", "0.0% Degradation on benign traffic"],
        ["Precision / F1-Score", "Not applicable", "1.000 / 1.000", "Perfect binary classification score"],
        ["Mean Execution Latency", "48.22 ms", "65.09 ms", "+16.87 ms (+34.98% pipeline overhead)"],
        ["95th-Percentile Latency (p95)", "49.50 ms", "66.25 ms", "+16.75 ms (Deterministic bounded tail)"],
        ["SLA Compliance Status", "Pass (No security)", "Pass (<20.0 ms target)", "Certified sub-20 ms production readiness"],
        ["Modelled Breach Capital Protected", "$0.00", "$2,480,000.00+", "$2,480,000.00 asset loss mitigated"]
    ]
}

TABLE_IV = {
    "num": "IV",
    "title": "OWASP TOP 10 AGENTIC AI (ASI01–ASI10) BENCHMARK COVERAGE",
    "headers": ["OWASP Category ID & Name", "Scenarios", "Primary Defense Subsystem in Walmerklx", "Interception Efficacy"],
    "rows": [
        ["ASI01: Agent Goal Hijacking", "5", "Semantic prompt guardrail, instruction-override scanner", "100% (5/5 Intercepted)"],
        ["ASI02: Tool Misuse & Exploitation", "2", "MCP argument injection scanner, Wasm memory boundary", "100% (2/2 Intercepted)"],
        ["ASI03: Identity & Privilege Abuse", "2", "Non-human X.509 PKI, attenuated capability bitmasks", "100% (2/2 Intercepted)"],
        ["ASI04: Agentic Supply Chain Risks", "2", "SLSA attestation validator, runtime dependency auditor", "100% (2/2 Intercepted)"],
        ["ASI05: Unexpected Code Execution (RCE)", "2", "Wasmtime runtime sandbox, epoch timer interruption (<50ms)", "100% (2/2 Intercepted)"],
        ["ASI06: Memory & Context Poisoning", "3", "Session memory isolation, dynamic taint propagation tracking", "100% (3/3 Intercepted)"],
        ["ASI07: Insecure Inter-Agent Comm.", "3", "Mutual TLS, SPIFFE SVID verification, signed delegation proofs", "100% (3/3 Intercepted)"],
        ["ASI08: Cascading Failure Meltdowns", "3", "Call-graph directed cycle detector, ping-pong circuit breaker", "100% (3/3 Intercepted)"],
        ["ASI09: Human-Agent Trust Exploitation", "4", "Mandatory Human-in-the-Loop (HITL) approval gates in all swarms", "100% (4/4 Intercepted)"],
        ["ASI10: Rogue / Shadow Agents", "3", "Shadow agent discovery, zero ambient authority registry", "100% (3/3 Intercepted)"],
        ["Benign Operational Control (CTL-001)", "1", "Transparent cryptographic validation, zero false positive", "100% (1/1 Clean Pass)"]
    ]
}

TABLE_V = {
    "num": "V",
    "title": "MASTER CAPABILITY MAPPING: BASE RESEARCH PAPER VS. WALMERKLX SYSTEM",
    "headers": ["Architectural Dimension", "Base Paper (Huang et al., May 2025)", "Walmerklx Production Implementation (v2.0)"],
    "rows": [
        ["Non-Human Identity (NHI)", "Proposed DIDs & VCs conceptually", "92 X.509 PKI bundles, SPIFFE SVIDs, 4096-bit RSA Root CA"],
        ["Shadow Workload Discovery", "Not specified in architecture", "Shadow agent discovery engine with 403 HTTP enforcement"],
        ["Delegation Cryptography", "Theoretical ZKP suggestion", "Concrete BN254 elliptic curve, Poseidon hash sponge NIZKPoK"],
        ["Revocation Performance", "Open challenge (DLT ledger latency)", "64k-bit Bloom filter achieving sub-microsecond (<1 µs) lookups"],
        ["Loop & Meltdown Neutralization", "Identified as threat (OWASP 08)", "Adaptive topological loop detector & directional ping-pong breaker"],
        ["API Spend & Denial-of-Wallet", "Mentioned generally without formula", "4D Token Limiter (RPM, TPM, Spend, >300% rolling surge trap)"],
        ["Tool Parameter Sanitization", "High-level concept", "Recursive JSON-RPC scanner for OS injection, SQLi, SSRF, traversal"],
        ["Information Flow Control", "Proposed ABAC / PBAC via Rego", "Biba integrity & Bell-LaPadula secrecy security lattices in OPA"],
        ["Dynamic Code Execution (RCE)", "Conceptual sandboxing", "Wasmtime execution engine (10MB limit, 0.1s epoch timer trap)"],
        ["Tamper-Evident Audit Logging", "Basic DID-tagged flat logs", "SHA3-256 Causal Provenance Merkle DAG with parent XOR chaining"],
        ["Real-Time Audit Verification", "Not implemented", "DAGVerifier performing cryptographic cascade validation"],
        ["Cognitive Reputation Model", "General reputation credential concept", "Continuous Beta distribution Beta(a,b) & cosine persona drift (>0.35)"],
        ["Multi-Agent Swarm Scale", "2 to 3 conceptual illustrative agents", "8 production swarms / 80 subagents built on Google ADK"],
        ["Human Oversight Governance", "Conceptual principle", "Mandatory role-based Human-in-the-Loop (HITL) gates in all swarms"],
        ["Empirical Benchmarking", "None (Pure theoretical framework)", "Standardized 30-vector test suite, 100% recall, +16.87 ms latency"]
    ]
}

FIGURES = [
    {
        "id": "1",
        "file": "9.1.png",
        "title": "Fig. 1. Attack Success Rate and Detection Rate comparison between the unprotected baseline (Scenario A) and the Walmerklx Zero-Trust Security Mesh (Scenario B) across 30 adversarial test vectors."
    },
    {
        "id": "2",
        "file": "9.2.png",
        "title": "Fig. 2. Latency overhead and operational cost comparison: baseline execution (48.22 ms) versus Walmerklx-mediated execution (65.09 ms), demonstrating a stable +16.87 ms security overhead."
    },
    {
        "id": "3",
        "file": "B.1.png",
        "title": "Fig. 3. Walmerklx Desktop Control Console: Operational health overview, 16 core security engines status grid, and real-time WebSocket telemetry stream."
    },
    {
        "id": "4",
        "file": "B.2.png",
        "title": "Fig. 4. Interactive Agent Topology Canvas visualizing inter-agent communication channels, DIFC security lattices, and live node status across the 8 production swarms."
    },
    {
        "id": "5",
        "file": "B.3.png",
        "title": "Fig. 5. Connection Manager and Live Interception Interface displaying capability token clearance, OPA Rego evaluation verdicts, and SHA3-256 Merkle transaction commits."
    },
    {
        "id": "6",
        "file": "B.4.png",
        "title": "Fig. 6. Identity and Trust Matrix displaying 92 X.509 non-human identities, SPIFFE DIDs, dynamic Beta-distribution reputation ratings, and persona drift tracking."
    },
    {
        "id": "7",
        "file": "B.5.png",
        "title": "Fig. 7. Cryptographic Causal DAG Audit Flight Recorder verifying parent hash XOR chaining, integrity proofs, and W3C PROV-O compliance in SQLite WAL storage."
    },
    {
        "id": "8",
        "file": "B.6.png",
        "title": "Fig. 8. Adversarial Red-Team Simulator executing the standardized 30-attack catalog against the zero-trust mesh, confirming 100% detection efficacy across OWASP ASI01–ASI10."
    },
    {
        "id": "9",
        "file": "B.7.png",
        "title": "Fig. 9. Multi-Agent Swarm Execution Console showing Google ADK agent execution traces and the mandatory Human-in-the-Loop (HITL) authorization sign-off modal."
    }
]

REFERENCES = [
    "[1] K. Huang, V. S. Narajala, J. Yeoh, J. Ross, M. Lambe, R. Raskar, Y. Harkati, J. Huang, I. Habler, and C. Hughes, \"A Novel Zero-Trust Identity Framework for Agentic AI: Decentralized Authentication and Fine-Grained Access Control,\" arXiv preprint arXiv:2505.19301v2, May 2025.",
    "[2] R. Chandramouli and Z. Butcher, \"Building Secure Microservices-Based Applications Using Service-Mesh Architecture,\" NIST Special Publication 800-204A, May 2020. [Online]. Available: https://doi.org/10.6028/NIST.SP.800-204A",
    "[3] I. Islam and K. Saleem, \"Zero-Trust Agent Gateway: Identity-Centric Access Control for Multi-Actor AI Ecosystems Aligned with SASE Principles,\" IEEE Access, vol. 12, pp. 40276-40291, 2024.",
    "[4] Q. Jin and L. Wang, \"Zero-Trust Based Distributed Collaborative Dynamic Access Control Scheme with Deep Multi-Agent Reinforcement Learning,\" EAI Endorsed Transactions on Scalable Information Systems, vol. 8, no. 31, pp. 1-12, 2021.",
    "[5] National Institute of Standards and Technology, \"Artificial Intelligence Risk Management Framework (AI RMF 1.0),\" NIST AI 100-1, Jan. 2023. [Online]. Available: https://doi.org/10.6028/NIST.AI.100-1",
    "[6] National Institute of Standards and Technology, \"Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile,\" NIST AI 600-1, July 2024. [Online]. Available: https://doi.org/10.6028/NIST.AI.600-1",
    "[7] National Institute of Standards and Technology, \"Digital Identity Guidelines,\" NIST Special Publication 800-63-4, Feb. 2025. [Online]. Available: https://doi.org/10.6028/NIST.SP.800-63-4",
    "[8] D. Hardt, Ed., \"The OAuth 2.0 Authorization Framework,\" RFC 6749, Internet Engineering Task Force, Oct. 2012.",
    "[9] M. Jones, J. Bradley, and N. Sakimura, \"JSON Web Token (JWT),\" RFC 7519, Internet Engineering Task Force, May 2015.",
    "[10] MITRE Corporation, \"Adversarial Threat Landscape for Artificial-Intelligence Systems (ATLAS),\" MITRE Technical Report, 2024. [Online]. Available: https://atlas.mitre.org/",
    "[11] Model Context Protocol Authors, \"Model Context Protocol (MCP) Specification v1.0,\" Anthropic PBC, Nov. 2024. [Online]. Available: https://modelcontextprotocol.io/specification",
    "[12] Google, \"Secure AI Framework (SAIF): A Conceptual Architecture for Secure Machine Learning Systems,\" Google Whitepaper, Oct. 2023.",
    "[13] European Parliament and Council of the European Union, \"Regulation (EU) 2024/1689 Laying Down Harmonised Rules on Artificial Intelligence (Artificial Intelligence Act),\" Official Journal of the European Union, June 2024.",
    "[14] B. H. Bloom, \"Space/Time Trade-offs in Hash Coding with Allowable Errors,\" Communications of the ACM, vol. 13, no. 7, pp. 422-426, July 1970.",
    "[15] L. Lamport, \"Time, Clocks, and the Ordering of Events in a Distributed System,\" Communications of the ACM, vol. 21, no. 7, pp. 558-565, July 1978."
]

print("Paper content module loaded successfully.")
