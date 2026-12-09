# System Architecture — Walmerklx

> Related documents: [README.md](README.md), [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [TECH_STACK.md](TECH_STACK.md), and [SECURITY.md](SECURITY.md).

## 1. Architecture overview

Walmerklx is a local multi-service architecture:

- **ADK swarm service:** FastAPI/Google ADK server on port 8000.
- **Zero-trust mesh service:** FastAPI security sidecar on port 8002.
- **Electron desktop console:** React renderer plus context-isolated Electron main/preload processes.
- **Local persistence:** SQLite databases and optional MongoDB provenance.

The desktop and direct API clients do not replace the mesh as the security enforcement plane.

```mermaid
flowchart LR
    classDef core fill:#414A4C,stroke:#C9A227,stroke-width:2px,color:#EEF0F7
    classDef silver fill:#41445F,stroke:#C0C0C0,stroke-width:2px,color:#EEF0F7
    classDef storage fill:#2D3048,stroke:#657691,stroke-width:2px,color:#EEF0F7

    UI["Electron Desktop Console"]:::core
    Main["Electron Main + Typed IPC"]:::silver
    ADK["ADK Playground :8000"]:::silver
    Mesh["Security Mesh :8002"]:::core
    SQLite["SQLite databases"]:::storage
    Mongo["Optional MongoDB provenance"]:::storage

    UI --> Main
    Main -->|"REST"| Mesh
    Main -->|"REST"| ADK
    Mesh --> SQLite
    Mesh -.->|"optional"| Mongo
    ADK -->|"agent execution"| ADK
```

## 2. Architecture style and decisions

The implementation is service-oriented and local-first. The mesh centralizes security enforcement while the ADK server owns domain agent execution and in-memory session state. Electron separates privileged operations into the main process and web content into the renderer.

Important design decisions:

- Independent ports allow direct mesh/API use without Electron.
- SQLite provides local persistence without requiring a server database.
- MongoDB is an optional provenance adapter.
- Context isolation prevents renderer access to raw IPC or Node APIs.
- No runtime UI sample data replaces unavailable backend state.

## 3. Frontend architecture

[SOFTWARES/WalmerklxClient/src/App.tsx](SOFTWARES/WalmerklxClient/src/App.tsx) owns view selection, backend health polling, WebSocket status and theme state.

- `src/views/`: operational screens.
- `src/components/`: shell, navigation, skeleton and degradation components.
- `src/services/`: HTTP/IPC and WebSocket client behavior.
- `electron/main.ts`: BrowserWindow, HTTP proxy, CSP and IPC handlers.
- `electron/preload.ts`: minimal `contextBridge` API.

The normal window has 14 source-defined screens plus setup. The standalone setup mode omits normal sidebar navigation.

## 4. Backend architecture

The Mesh source separates responsibilities:

| Module | Responsibility |
|---|---|
| `gateway/` | MCP, token limits and circuit breaking |
| `mesh/` | Identity, capability, revocation, SPIFFE and shadow discovery |
| `security/` | DLP, guardrails, risk, provenance and decisions |
| `siem/` | Trust and behavioral telemetry |
| `soar/` | Quarantine and escalation |
| `opaf/` | DIFC policy evaluation |
| `audit/` | DAG logging and verification |
| `wasm_sandbox/` | Wasmtime tool execution |

The ADK server in `ADK_Playground/playground_server.py` registers eight swarms and 80 subagent entries and exposes run, attack, trust, SOAR, provenance and test routes.

## 5. Service relationships

```mermaid
sequenceDiagram
    participant Desktop
    participant Main as Electron Main
    participant Mesh
    participant Store as SQLite/MongoDB

    Desktop->>Main: IPC method
    Main->>Mesh: Restricted HTTP request
    Mesh->>Mesh: Identity, capability, policy, DLP, budget, trust
    Mesh->>Store: Persist decision/provenance/audit
    Store-->>Mesh: Stored state
    Mesh-->>Main: JSON result or HTTP error
    Main-->>Desktop: Typed IPC result
```

## 6. Request-response lifecycle

1. A desktop or direct client submits an HTTP/MCP/chat request.
2. Pydantic or route-specific code validates the request.
3. `/intercept` evaluates identity, capability, provenance, DLP, guardrail, DIFC, trust, limits and loop state.
4. The mesh allows or denies the operation and may execute a sandboxed tool.
5. A decision, provenance node and DAG event may be persisted.
6. JSON or WebSocket telemetry is returned.
7. The desktop renderer displays live or degraded status.

## 7. Data flow

```mermaid
flowchart TD
    classDef core fill:#41445F,stroke:#C9A227,color:#EEF0F7
    classDef data fill:#2D3048,stroke:#C0C0C0,color:#EEF0F7

    Input["Agent/API/Desktop Input"]:::core --> Validate["Pydantic/Parameter Validation"]:::core
    Validate --> Identity["Identity and Capability"]:::core
    Identity --> Policy["DIFC/OPA/DLP/Guardrail"]:::core
    Policy --> Budget["RPM/TPM/Cost/Loop Checks"]:::core
    Budget --> Trust["Risk and Bayesian Trust"]:::core
    Trust --> Decision{"Allow or Deny"}:::core
    Decision -->|Allow| Sandbox["Optional WASM execution"]:::core
    Decision -->|Deny| SOAR["SOAR action"]:::core
    Sandbox --> Audit["Provenance and DAG"]:::data
    SOAR --> Audit
    Audit --> Response["JSON/API/WebSocket response"]:::data
```

## 8. Authentication and authorization

The mesh uses workload identity and capabilities. Certificate/SPIFFE, replay nonce, signed capability and revocation modules are source-implemented. OPA/DIFC and tool registry labels provide authorization policy.

The local desktop does not implement end-user login or a role database. Desktop roles are operational personas only and are not enforced by a separate user session system.

## 9. Deployment architecture

The scripts start the mesh and ADK in separate PowerShell processes and optionally build/run Electron. The Electron main process uses 127.0.0.1 defaults:

- Mesh: `http://127.0.0.1:8002`
- ADK: `http://127.0.0.1:8000`
- WebSocket: `ws://127.0.0.1:8002/ws/telemetry`
- Vite development: `http://127.0.0.1:5173`

No Docker, Kubernetes, hosted reverse proxy or cloud resource deployment is verified.

## 10. Known limitations

- ADK execution sessions are process-memory state.
- SQLite is local and not distributed consensus storage.
- MongoDB, SPIFFE and live providers require external configuration.
- No browser/mobile deployment target is confirmed.
- No formal HA, backup or disaster-recovery deployment is documented.
