# Data-Flow Diagrams — Walmerklx

> **Document ID:** `GOV-DFD-001`  
> **NIST AI RMF Alignment:** `MAP 1.2`, `MAP 2.1`, `MAP 3.5`  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31`

---

## 1. End-to-End Production Trust-Boundary Data Flow

```mermaid
flowchart TD
    subgraph TB1["TB-1: Client (Untrusted Operator Surface)"]
        Console["walmerklx-console (:8109)\nElectron / React UI — NO secrets, NO policy logic"]
    end

    subgraph TB2["TB-2: Edge DMZ"]
        GW["walmerklx-gateway (:8100)\nStrip spoofed headers | Verify JWT | Inject tenant_id"]
    end

    subgraph TB3["TB-3: Internal Zero-Trust Security Mesh"]
        ID["walmerklx-identity (:8101)\nSPIFFE/SPIRE | Capabilities | Revocation"]
        POL["walmerklx-policy (:8102)\nDefault-deny AuthZ | 9 audit answers | DIFC"]
        AUD["walmerklx-audit (:8106)\nSHA3-256 DAG | Merkle batches"]
        TEL["walmerklx-telemetry (:8107)\nOTel metrics/traces | SIEM | SLOs"]
        ADM["walmerklx-admin-api (:8108)\nAdmin RBAC | SOAR quarantine | Kill-switch"]
    end

    subgraph TB4["TB-4: Orchestration & Execution Plane"]
        ORCH["walmerklx-agent-orchestrator (:8103)\n8 Swarms / 80 Subagents"]
        TOOL["walmerklx-tool-gateway (:8104)\nAutonomy Profiles | Schema/SSRF/FS/Shell | WASM"]
        MODEL["walmerklx-model-gateway (:8105)\nAllowlist | DLP | Prompt Guard | Quotas/Budgets"]
    end

    subgraph TB5["TB-5: External AI Providers"]
        LLM["Google Gemini / Groq APIs\n(Training opt-out | Region-checked)"]
    end

    subgraph TB6["TB-6: Data & Immutable Evidence Plane"]
        PG[("PostgreSQL\n(TLS + FORCE RLS + PITR)")]
        WORM[("Object Storage\n(WORM Object Lock)")]
        REDIS[("Redis TLS\n(Rate Limits & Locks)")]
        BUS["Kafka / NATS (mTLS)\nDurable Events"]
        LOG["OpenSearch / Loki / SIEM\n(Redacted JSON Logs)"]
    end

    Console -->|"HTTPS + Bearer Token"| GW
    GW -->|"Verified 11-field Context"| ORCH
    GW --> ADM
    GW --> TEL

    ORCH --> POL
    ORCH --> ID
    ORCH --> TOOL
    ORCH --> MODEL
    ORCH --> BUS

    TOOL --> POL
    TOOL --> AUD
    MODEL -->|"DLP-redacted prompt"| LLM
    LLM -->|"DLP-scanned response"| MODEL
    MODEL --> AUD
    ADM --> POL
    ADM --> ID
    ADM --> AUD

    POL --> PG
    ID --> PG
    AUD --> PG
    AUD --> WORM
    GW --> REDIS
    TEL --> LOG
```

---

## 2. LLM Inference & DLP Data-Flow Pipeline (`walmerklx-model-gateway`)

Shows how sensitive data is scrubbed and policy-checked *before* leaving Walmerklx and *before* returning to an agent.

```mermaid
sequenceDiagram
    participant Agent as Agent Worker (:8103)
    participant MGW as walmerklx-model-gateway (:8105)
    participant DLP as DLPScanner (17 rules)
    participant Guard as PromptGuardrail (11 vectors)
    participant LLM as External Provider (Gemini / Groq)
    participant Audit as Audit Ledger (Hash-Chained)

    Agent->>MGW: CompletionGatewayRequest (tenant_id, agent_id, model, classification, nonce)
    MGW->>MGW: Validate schema, allowlist, promoted/not revoked, mock-block
    MGW->>MGW: Enforce classification <= model.max_data_classification, region, ZDR
    MGW->>MGW: Check replay nonce, timestamp freshness, tenant quota & USD budget
    MGW->>Guard: Scan inbound prompt for injection / jailbreak / exfil
    alt Injection score >= 0.70
        Guard-->>MGW: BLOCK
        MGW->>Audit: Log DENY (no raw secrets)
        MGW-->>Agent: 403 Forbidden
    else Clean
        MGW->>DLP: Scan & redact secrets/PII in prompt
        DLP-->>MGW: Redacted prompt + sanitized findings
        MGW->>LLM: HTTPS inference request (circuit-breaker protected)
        LLM-->>MGW: ProviderResult (text, tokens, model_version)
        MGW->>Guard: Scan outbound completion
        MGW->>DLP: Redact any leaked secrets/PII in response
        MGW->>MGW: Record actual cost & verify model_version drift
        MGW->>Audit: Log ALLOW (11-field context, hash-chained)
        MGW-->>Agent: Redacted completion + token/cost metadata
    end
```

---

## 3. Tool Execution & Dual-Control Data Flow (`walmerklx-tool-gateway`)

```mermaid
flowchart TD
    Req["ToolInvocationRequest\n(tenant_id, agent_id, tool_name, args, idempotency_key)"] --> Shell{"Shell / Injection\nBlock?"}
    Shell -->|Yes| Deny["403 DENY + Audit"]
    Shell -->|No| Allowlist{"In ToolContract\nallowlist?"}
    Allowlist -->|No| Deny
    Allowlist -->|Yes| Autonomy{"Within Agent\nAutonomyLevel,\nRisk & Budget?"}
    Autonomy -->|No| Deny
    Autonomy -->|Yes| Guards["Typed I/O Schema\nTenant Resource Prefix\nFS Traversal & SSRF/Metadata Check\nMemory & Timeout Limits"]
    Guards -->|Fail| Deny
    Guards -->|Pass| HighRisk{"High-Risk\nCategory?"}
    HighRisk -->|Yes| Dual{"Valid policy_decision_id\nAND (human_approval_id\nOR workflow_id)?"}
    Dual -->|No| Deny
    Dual -->|Yes| Idem{"Mutation?\nCheck Idempotency Key"}
    HighRisk -->|No| Idem
    Idem -->|Conflict| Conflict["409 Conflict"]
    Idem -->|Replay| Cached["Return cached result"]
    Idem -->|New| DryRun{"dry_run=true?"}
    DryRun -->|Yes| Sim["Return simulated plan"]
    DryRun -->|No| Exec["Execute (WASM Sandbox / Bounded Handler)"]
    Exec --> Hash["Append hash-chained\ntenant-scoped audit record"]
    Hash --> Out["Return validated output + compensating action ref"]
```

---

## 4. Telemetry, Redaction & Audit Flow

```mermaid
flowchart LR
    Svcs["Services (:8100–:8108)\nStructuredJsonFormatter v1.0"] -->|"Auto-redact secrets\n& raw prompts"| OTel["OpenTelemetry Collector\n(:4317 gRPC / :4318 HTTP)"]
    OTel --> Prom["Prometheus (:8889)\nSLOs & Alerts"]
    OTel --> SIEM["OpenSearch / Loki / SIEM\n(HTTPS + KMS)"]
    Svcs -->|"SHA3-256 DAG\n9 audit answers + 11-field ctx"| Audit["walmerklx-audit (:8106)"]
    Audit --> PG[("PostgreSQL audit_events\n(Append-only trigger)")]
    Audit -->|"Sealed Merkle batch"| WORM[("WORM Object Lock\n(External Anchor)")]
```

---

## 5. Canonical 11-Field Cross-Service Request Context

Every edge-to-service and service-to-service hop carries the `WorkloadRequestContext` headers defined in [`docs/WORKLOAD_IDENTITY.md`](../WORKLOAD_IDENTITY.md):

`X-Trace-ID`, `X-Request-ID`, `X-Tenant-ID`, `X-Source-Workload-ID`, `X-Destination-Workload-ID`, `X-Agent-ID`, `X-User-ID`, `X-Capability-ID`, `X-Policy-Decision-ID`, `X-Parent-Task-ID`, `X-Risk-Classification`.
