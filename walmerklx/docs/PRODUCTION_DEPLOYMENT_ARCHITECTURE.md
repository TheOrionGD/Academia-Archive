# Production Deployment Architecture — Walmerklx

> Generated from [`walmerklx_platform/common/registry.py`](../walmerklx_platform/common/registry.py), [`deploy/docker-compose.yml`](../deploy/docker-compose.yml), and [`deploy/k8s/kustomization.yaml`](../deploy/k8s/kustomization.yaml).

## 1. Canonical Service Topology

All production services are registered in `SERVICE_REGISTRY` (`walmerklx_platform/common/registry.py`):

| Service | Default Port | Env Override | Trust Zone | Responsibility |
| :--- | :---: | :--- | :--- | :--- |
| `walmerklx-gateway` | `8100` | `WALMERKLX_GATEWAY_URL` | `edge` | Single external API Gateway, authn/tenant boundary, header sanitization |
| `walmerklx-identity` | `8101` | `WALMERKLX_IDENTITY_URL` | `mesh` | DID/SPIFFE identity, capability issuance, delegation, revocation, token verify |
| `walmerklx-policy` | `8102` | `WALMERKLX_POLICY_URL` | `mesh` | Server-side OPA/DIFC policy evaluation and risk-based authorization |
| `walmerklx-agent-orchestrator` | `8103` | `WALMERKLX_ORCHESTRATOR_URL` | `compute` | Multi-agent swarm registry and tenant-scoped workflow orchestration |
| `walmerklx-tool-gateway` | `8104` | `WALMERKLX_TOOL_GATEWAY_URL` | `execution` | Strict tool allowlist, MCP RPC boundary, and sandboxed execution gateway |
| `walmerklx-model-gateway` | `8105` | `WALMERKLX_MODEL_GATEWAY_URL` | `execution` | Centralized LLM inference gateway with DLP, guardrails, and token budgets |
| `walmerklx-audit` | `8106` | `WALMERKLX_AUDIT_URL` | `mesh` | Append-only tenant-scoped cryptographic audit DAG and provenance ledger |
| `walmerklx-telemetry` | `8107` | `WALMERKLX_TELEMETRY_URL` | `observability` | Metrics aggregation, anomaly telemetry, and operator event stream |
| `walmerklx-admin-api` | `8108` | `WALMERKLX_ADMIN_API_URL` | `control-plane` | Privileged admin control plane (SOAR quarantine, tenant policy, kill-switch) |
| `walmerklx-console` | `8109` | `WALMERKLX_CONSOLE_URL` | `client` | Operator console UI only (NOT a security boundary) |

## 2. Deployment Artifacts

- **Console image & reverse proxy:** `walmerklx-console/Dockerfile`, `walmerklx-console/nginx.conf`
- **Local multi-service orchestration:** `deploy/docker-compose.yml`
- **Kubernetes (Kustomize, namespace `walmerklx`):**
  - `deploy/k8s/kustomization.yaml`
  - `deploy/k8s/namespace.yaml`
  - `deploy/k8s/network-policies.yaml`
  - `deploy/k8s/services.yaml`
- **OpenTelemetry Collector:** `deploy/otel/otel-collector-config.yaml`

## 3. Edge & Trust-Boundary Controls

- Only `walmerklx-gateway` (`:8100`) is exposed externally. Internal services are routed via `ROUTE_MAP` in `walmerklx-gateway/main.py` (`identity`, `policy`, `orchestrator`, `tools`, `models`, `audit`, `telemetry`, `admin`).
- Spoofable client identity headers are stripped by `strip_untrusted_identity_headers()` before injecting server-verified tenant and principal claims plus the 11-field `WorkloadRequestContext`.
- `walmerklx-console` is strictly an operator UI and never acts as a security or authorization boundary.

## 4. Production Fail-Closed Startup Gates

Enforced by `validate_runtime_config()` (`walmerklx_platform/common/walmerklx_env.py`) and documented in `config/production.env.example`:

- Rejects `MOCK_LLM` and `INTEGRATION_TEST` in production.
- Requires live LLM API credentials when `require_llm=True`.
- Requires `SPIFFE_ENFORCE=true` and `SPIFFE_ENDPOINT_SOCKET` when `require_spiffe=True`.
- Requires explicit non-wildcard `WALMERKLX_CORS_ORIGINS`.
- Rejects `localhost` / loopback URLs for `WALMERKLX_MESH_URL` and `WALMERKLX_PLAYGROUND_URL`.
- Validates the production data plane when `require_data_plane=True`.
