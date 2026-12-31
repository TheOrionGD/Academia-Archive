# Observability — Walmerklx

> Generated from [`walmerklx_platform/common/observability.py`](../walmerklx_platform/common/observability.py), [`deploy/otel/otel-collector-config.yaml`](../deploy/otel/otel-collector-config.yaml), and [`config/slos.yaml`](../config/slos.yaml).

## 1. Vendor-Neutral OpenTelemetry Pipeline

Walmerklx emits OpenTelemetry traces, metrics, and structured JSON logs across services using OTLP:

| Signal | Receiver | Processors | Exporter |
| :--- | :--- | :--- | :--- |
| **Traces** | OTLP (`gRPC :4317`, `HTTP :4318`) | `memory_limiter`, `attributes/redact`, `batch` | `debug` (configurable upstream) |
| **Metrics** | OTLP (`gRPC :4317`, `HTTP :4318`) | `memory_limiter`, `batch` | `prometheus` (`:8889`, namespace `walmerklx`), `debug` |
| **Logs** | OTLP (`gRPC :4317`, `HTTP :4318`) | `memory_limiter`, `attributes/redact`, `batch` | `debug` (configurable upstream) |

### Collector Attribute Redaction

`deploy/otel/otel-collector-config.yaml` deletes sensitive attributes (`authorization`, `api_key`, `prompt`, `raw_prompt`) in the `attributes/redact` processor before batching/export.

## 2. Environment Configuration

From `config/production.env.example`:

- `OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4317`
- `OTEL_EXPORTER_OTLP_PROTOCOL=grpc`
- `OTEL_TRACES_EXPORTER=otlp`
- `OTEL_METRICS_EXPORTER=otlp`
- `OTEL_LOGS_EXPORTER=otlp`
- `LOG_LEVEL=INFO`

## 3. End-to-End Trace Propagation

W3C Trace Context headers (`traceparent` and `X-Trace-Id`) propagate across:

- **`walmerklx-console` (Electron main process):** `electron/main.ts` generates a W3C trace context per `backendFetch` request and returns `traceId`.
- **`walmerklx-console` (renderer fallback):** `src/services/apiClient.ts` attaches `traceparent` and `X-Trace-Id` on `directFetch` requests.
- **`walmerklx-gateway` (`:8100`):** forwards verified `WorkloadRequestContext` headers (including `trace_id` and `request_id`).
- **`walmerklx-gateway/proxy/interceptor.py`:** extracts or generates `traceparent` / `X-Trace-Id`, forwards them upstream, logs them in audit DAG events and WebSocket events, and echoes them on responses.
- **Platform services (`walmerklx_platform/common/observability.py`):** correlates `trace_id`, `otel_trace_id`, and `span_id` across spans and structured logs, and exposes `/metrics` including `walmerklx_requests_total`, `walmerklx_policy_decisions_total`, and `walmerklx_policy_latency_ms`.

## 4. Service-Level Objectives (SLOs)

Defined in [`config/slos.yaml`](../config/slos.yaml):

| ID | SLO | Metric | Target | Window |
| :--- | :--- | :--- | :--- | :--- |
| `slo-gateway-availability` | Gateway availability | `gateway.availability.ratio` | `>= 0.999` | `30d` |
| `slo-policy-latency-p99` | Policy decision latency (p99) | `walmerklx.policy.latency.ms.p99` | `< 150.0 ms` | `7d` |
| `slo-privileged-actions-audited` | Privileged actions audited | `audit.privileged_actions.coverage_ratio` | `== 1.0` | `30d` |
| `slo-unauth-tool-calls` | Unauthenticated production tool calls | `walmerklx.security.unauthenticated_tool_calls.total` | `== 0.0` | `30d` |
| `slo-critical-image-vulns` | Critical vulnerabilities in release images | `release.image.critical_vulnerabilities` | `== 0.0` | `per_release` |
| `slo-rpo` | Recovery point objective (RPO) | `recovery.rpo.seconds` | `< 300.0 s` | `continuous` |
| `slo-rto` | Recovery time objective (RTO) | `recovery.rto.seconds` | `< 1800.0 s` | `per_incident` |
