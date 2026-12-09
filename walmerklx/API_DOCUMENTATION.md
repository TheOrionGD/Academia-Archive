# API Documentation — Walmerklx

> Source: [ARCHITECTURE.md](ARCHITECTURE.md), `walmerklx_system/Mesh/src/main.py`, and `walmerklx_system/ADK_Playground/playground_server.py`.

## 1. API overview

Walmerklx exposes two local FastAPI services:

| Service | Base URL | Source |
|---|---|---|
| Security mesh | `http://127.0.0.1:8002` | `walmerklx_system/Mesh/src/main.py` |
| ADK playground | `http://127.0.0.1:8000` | `walmerklx_system/ADK_Playground/playground_server.py` |

The repository does not define an external API version prefix for all routes. `/mcp/v1/rpc` and `/v1/chat/completions` are the only explicit versioned areas found.

## 2. Authentication and authorization

No user login bearer scheme is implemented for these local routes. The mesh has workload, capability, SPIFFE/certificate, DIFC and SOAR authorization mechanisms. The chat gateway reads `X-Agent-ID` as an agent identifier.

An external API must trust local network placement unless additional deployment authentication is added. This is a known deployment limitation.

## 3. Mesh health and status

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Component health |
| `GET` | `/api/system/status` | System status, DAG integrity, quarantine and layers |
| `GET` | `/metrics` | Prometheus text metrics |
| `GET` | `/ws/telemetry` | WebSocket telemetry |

`/health` and `/api/system/status` are the desktop health sources.

## 4. Interception and gateway

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/intercept` | Full agent security pipeline |
| `POST` | `/run` | Protected execution pipeline |
| `POST` | `/mcp/v1/rpc` | MCP JSON-RPC gateway |
| `POST` | `/v1/chat/completions` | Guarded chat-completion-compatible gateway |

### `/intercept` request

```json
{
  "request_id": "req-example",
  "source_agent": "did:walmerklx:test-source",
  "destination_agent": "did:walmerklx:test-target",
  "action": "read",
  "resource": "document",
  "payload": "example",
  "tool": "registry_lookup",
  "timestamp": 1770000000.0,
  "agent_id": "did:walmerklx:test-agent",
  "source_type": "AGENT_MESSAGE",
  "parent_prov_ids": []
}
```

All fields except optional capability/provenance/certificate/source fields are required by `AgentRequest`. The mesh returns a structured decision response where applicable.

### Chat request

```json
{
  "model": "walmerklx-agent-v1",
  "messages": [{"role": "user", "content": "Example prompt"}],
  "stream": false,
  "temperature": 0.7
}
```

## 5. Capability APIs

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/capability/issue` | Issue signed scoped capability |
| `POST` | `/api/capability/delegate` | Delegate restricted capability |
| `POST` | `/api/capability/verify` | Verify signed capability |
| `POST` | `/api/capability/revoke` | Revoke capability |
| `POST` | `/api/capability/delegate-zk` | Issue ZK delegation token |
| `POST` | `/api/capability/verify-zk` | Verify ZK delegation token |

## 6. Provenance and audit APIs

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/provenance/register` | Register provenance |
| `POST` | `/api/provenance/propagate` | Propagate lineage |
| `GET` | `/api/provenance/agent/{agent_id}` | Agent provenance summary |
| `GET` | `/api/provenance/lineage/{prov_id}` | Lineage report |
| `POST` | `/api/provenance/taint/{prov_id}` | Mark provenance tainted |
| `GET` | `/dag/verify` | Verify DAG |
| `GET` | `/dag/trace/{request_id}` | Trace request |
| `GET` | `/dag/provenance/{request_id}` | Request provenance |
| `GET` | `/dag/attack/{request_id}` | Request attack event |
| `GET` | `/api/dag/events` | Query DAG events |
| `GET` | `/api/dag/merkle-proof/{node_id}` | Merkle proof |
| `GET` | `/api/flight-recorder/export` | Export audit records |

## 7. Trust, SIEM and SOAR

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/siem/analyze` | Entropy/drift analysis |
| `POST` | `/api/siem/register-baseline` | Register semantic baseline |
| `GET` | `/api/trust/{agent_id}` | Trust metrics |
| `POST` | `/api/trust/record` | Record trust evidence |
| `GET` | `/api/trust-matrix` | Trust matrix |
| `POST` | `/api/soar/quarantine` | Quarantine agent |
| `POST` | `/api/soar/release` | Release agent |
| `GET` | `/api/soar/quarantined` | List quarantine state |
| `POST` | `/api/soar/execute` | Execute SOAR action |

SOAR actions declared by source: `MONITOR`, `RESTRICT`, `QUARANTINE`, `TERMINATE`.

## 8. Policy and gateway controls

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/policy/evaluate` | Evaluate policy |
| `GET` | `/api/policy/tool-registry` | List tool security labels |
| `GET` | `/api/mesh/token-budget/{agent_id}` | Read token budget |
| `POST` | `/api/mesh/token-budget/{agent_id}` | Update budget |
| `GET` | `/api/mesh/circuit-breakers` | List breakers |
| `POST` | `/api/mesh/circuit-breakers/reset/{agent_id}` | Reset breaker |
| `GET` | `/api/mesh/shadow-agents` | List shadow agents |
| `POST` | `/api/mesh/shadow-agents/clear` | Clear shadow discovery list |
| `POST` | `/api/mesh/dlp/scan` | Scan text |
| `POST` | `/api/mesh/dlp/redact` | Redact text |
| `GET` | `/api/mesh/swarms` | Swarm summary |

## 9. ADK playground APIs

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/agents` | Registered swarms/subagent metadata |
| `POST` | `/api/run` | Execute or resume agent workflow |
| `GET` | `/api/attacks` | Attack catalog |
| `POST` | `/api/attacks/simulate` | Posture simulation |
| `GET` | `/api/flight-recorder/replay/{attack_id}` | Replay stages |
| `GET` | `/api/trust-matrix` | ADK trust matrix |
| `GET` | `/api/system/status` | ADK status |
| `POST` | `/api/soar/quarantine` | ADK quarantine action |
| `POST` | `/api/soar/release` | ADK release action |
| `GET` / `POST` | `/api/tests/run` | Run in-process suite |
| `GET` | `/api/provenance/blocks` | Audit blocks |
| `POST` | `/api/provenance/verify` | Verify audit |
| `GET` | `/api/demo/scenarios` | Registered demo scenarios |

## 10. Headers and errors

- Mesh chat identifies an agent with `X-Agent-ID`; default is `did:walmerklx:llm_client`.
- JSON is the primary request/response format.
- FastAPI/Pydantic validation uses HTTP 422-style validation behavior.
- Policy, prompt guardrail and DLP failures include HTTP 403 or structured 403 detail.
- Missing attack/agent resources use HTTP 404.
- Budget violations use HTTP 429.
- General exceptions may use HTTP 400 or 5xx according to route implementation.

No application-wide rate-limit header contract or webhook contract is implemented.
