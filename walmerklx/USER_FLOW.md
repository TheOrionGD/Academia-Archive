# User Journey Documentation — Walmerklx

> Cross-references: [PRD.md](PRD.md), [DESIGN.md](DESIGN.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [ARCHITECTURE.md](ARCHITECTURE.md).

## 1. Roles and permissions

| Role | Source | Available operations |
|---|---|---|
| Desktop operator | Human operator | Monitor health, inspect agents, topology, policy, trust and audit |
| Security administrator | Human operator | Evaluate policy, issue/revoke capabilities, quarantine/release workloads |
| Agent | DID/workload | Submit protected requests subject to mesh checks |
| Tool caller | MCP/chat/API client | Call supported mesh gateway routes |

The desktop has no separate login/role database. These roles describe operational personas, not implemented end-user authorization.

## 2. Registration and login

**Status:** Not implemented.

There is no application registration, password reset, OAuth login or desktop account session. Workload identity is managed through certificates, DIDs and capabilities in the mesh.

## 3. Local onboarding

```mermaid
flowchart TD
    A["Install Python 3.11-3.13 and Node.js"] --> B["Create ADK virtual environment"]
    B --> C["Install Mesh and ADK dependencies"]
    C --> D["Install desktop npm dependencies"]
    D --> E["Configure optional .env values"]
    E --> F["Run run_local or start_ecosystem"]
    F --> G["Wait for Mesh :8002 health"]
    F --> H["Wait for ADK :8000 agent registry"]
    G --> I["Build/open Electron client"]
    H --> I
    I --> J["Complete standalone setup if needed"]
```

## 4. Main desktop navigation

The desktop starts in setup mode until setup is completed or launched standalone. Normal mode provides setup, overview, agent registry, topology, connection, policy, identity, attack, provenance, SOAR, configuration, audit, diagnostics and settings views.

## 5. System overview journey

1. Open the desktop.
2. The app polls `/health`, `/api/system/status` and ADK `/api/agents`.
3. The header shows mesh, ADK and WebSocket status.
4. The overview shows DAG integrity and quarantine counts.
5. The operator manually refreshes or waits for the 12-second polling interval.

```mermaid
sequenceDiagram
    participant UI as Desktop Renderer
    participant Main as Electron Main
    participant Mesh
    participant ADK

    UI->>Main: poll health/status
    Main->>Mesh: GET /health
    Main->>Mesh: GET /api/system/status
    Main->>ADK: GET /api/agents
    Mesh-->>Main: live or error response
    ADK-->>Main: live or error response
    Main-->>UI: structured result
    UI->>UI: render live state or degradation state
```

## 6. Agent registry journey

1. Open Agent Registry.
2. The desktop calls `/api/agents` on the ADK server.
3. A valid response exposes eight swarms and 80 subagent registry entries.
4. The operator selects a swarm/subagent for registry details.
5. Agent Topology uses returned topology metadata for rendering.

Unavailable ADK state must remain explicit rather than becoming synthetic agents.

## 7. Protected connection journey

1. Open Connection Manager.
2. Enter source, destination, action, resource, payload and tool.
3. Submit through `/intercept`.
4. The mesh validates and evaluates the request.
5. The response reports allow/deny, risk, trust, policy and optional provenance data.
6. The audit view or DAG trace can be used to investigate the outcome.

```mermaid
flowchart TD
    A["Operator supplies request"] --> B["Electron IPC request"]
    B --> C["POST /intercept"]
    C --> D["Validate identity and fields"]
    D --> E["Evaluate capability and DIFC"]
    E --> F["Scan DLP and guardrails"]
    F --> G["Check limits and circuit state"]
    G --> H{"Decision"}
    H -->|Allow| I["Optional WASM execution"]
    H -->|Deny| J["SOAR or deny response"]
    I --> K["Persist provenance/audit"]
    J --> K
    K --> L["Return result"]
```

## 8. Attack simulation journey

1. Open Adversarial Defense.
2. Call the ADK or mesh attack catalog.
3. Select an attack and posture.
4. Submit a simulation request.
5. Review the returned stages and decision.
6. Cross-check audit/provenance information when available.

Source-defined postures include surveillance, deweaponize/sanitize and lockdown.

## 9. SOAR journey

1. Open SOAR & Quarantine.
2. Inspect quarantined workload identifiers.
3. Submit quarantine or release with an optional reason.
4. A confirmation is used where implemented.
5. Refresh quarantine state and trust indicators.

## 10. Error and exception paths

| Condition | Behavior |
|---|---|
| Backend unavailable | Unavailable/disconnected state |
| Request validation failure | HTTP 422 or route-specific validation response |
| Policy/guardrail/DLP deny | HTTP 403 or deny/structured detail |
| Unknown agent/attack | HTTP 404 |
| Budget violation | HTTP 429 |
| No audit data | Explicit empty state |
| Stale cached data | Stale label/time if implemented |

## 11. Session ending

Closing Electron ends the desktop session. Setup completion and theme are stored in local storage; backend processes continue until terminated through their terminals or process controls.

## 12. Cross-references

- [Getting started](README.md)
- [Design](DESIGN.md)
- [Architecture](ARCHITECTURE.md)
- [API reference](API_DOCUMENTATION.md)
