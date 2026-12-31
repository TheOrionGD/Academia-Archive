"""Vendor-neutral OpenTelemetry observability for Walmerklx services.

Provides correlated traces, metrics, and structured JSON logs using the
OpenTelemetry API/SDK (https://opentelemetry.io/docs/what-is-opentelemetry/).

Required production signals:
  Metrics (14):
    - Request rate (walmerklx.requests.total)
    - Allow/deny rate (walmerklx.policy.decisions.total)
    - Policy latency (walmerklx.policy.latency.ms)
    - Model latency (walmerklx.model.latency.ms)
    - Tool latency (walmerklx.tool.latency.ms)
    - Error rate (walmerklx.errors.total)
    - Queue depth (walmerklx.queue.depth)
    - Token usage (walmerklx.model.tokens.total)
    - Cost by tenant and agent (walmerklx.model.cost.usd)
    - Circuit-breaker trips (walmerklx.circuit_breaker.trips.total)
    - Sandbox timeouts (walmerklx.sandbox.timeouts.total)
    - Prompt-injection detections (walmerklx.security.prompt_injection.total)
    - DLP detections (walmerklx.security.dlp.total)
    - Human approval latency (walmerklx.human_approval.latency.ms)

  Traces (8):
    - walmerklx.user.request
    - walmerklx.agent.orchestration
    - walmerklx.agent.to_agent
    - walmerklx.policy.decision
    - walmerklx.model.request
    - walmerklx.tool.call
    - walmerklx.db.operation
    - walmerklx.audit.write

  Logs:
    - Structured JSON only, stable event schema (v1.0)
    - No secrets, no raw sensitive prompts
    - Trace and request correlation
    - Explicit security event categories
"""

from __future__ import annotations

import contextvars
import json
import logging
import os
import re
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Iterator, List, Mapping, Optional, Sequence, Tuple

from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Span, SpanKind, Status, StatusCode
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

# ---------------------------------------------------------------------------
# Constants & Canonical Signal Catalog
# ---------------------------------------------------------------------------

LOG_SCHEMA_VERSION = "1.0"
REDACTED = "[REDACTED]"


class EventCategory(str, Enum):
    """Explicit security & operational event categories for structured logs."""

    AUTHN = "AUTHN"
    AUTHZ = "AUTHZ"
    POLICY_DECISION = "POLICY_DECISION"
    MODEL_INVOCATION = "MODEL_INVOCATION"
    TOOL_EXECUTION = "TOOL_EXECUTION"
    AUDIT_WRITE = "AUDIT_WRITE"
    PROMPT_INJECTION = "PROMPT_INJECTION"
    DLP_DETECTION = "DLP_DETECTION"
    CIRCUIT_BREAKER = "CIRCUIT_BREAKER"
    SANDBOX_TIMEOUT = "SANDBOX_TIMEOUT"
    HUMAN_APPROVAL = "HUMAN_APPROVAL"
    TENANT_BOUNDARY = "TENANT_BOUNDARY"
    RATE_LIMIT = "RATE_LIMIT"
    AGENT_ORCHESTRATION = "AGENT_ORCHESTRATION"
    AGENT_TO_AGENT = "AGENT_TO_AGENT"
    DB_OPERATION = "DB_OPERATION"
    HTTP_REQUEST = "HTTP_REQUEST"
    SYSTEM = "SYSTEM"


REQUIRED_METRICS: Tuple[str, ...] = (
    "walmerklx.requests.total",
    "walmerklx.policy.decisions.total",
    "walmerklx.policy.latency.ms",
    "walmerklx.model.latency.ms",
    "walmerklx.tool.latency.ms",
    "walmerklx.errors.total",
    "walmerklx.queue.depth",
    "walmerklx.model.tokens.total",
    "walmerklx.model.cost.usd",
    "walmerklx.circuit_breaker.trips.total",
    "walmerklx.sandbox.timeouts.total",
    "walmerklx.security.prompt_injection.total",
    "walmerklx.security.dlp.total",
    "walmerklx.human_approval.latency.ms",
)

REQUIRED_TRACE_SPANS: Tuple[str, ...] = (
    "walmerklx.user.request",
    "walmerklx.agent.orchestration",
    "walmerklx.agent.to_agent",
    "walmerklx.policy.decision",
    "walmerklx.model.request",
    "walmerklx.tool.call",
    "walmerklx.db.operation",
    "walmerklx.audit.write",
)

# ---------------------------------------------------------------------------
# Correlation Context (async/thread-safe via contextvars)
# ---------------------------------------------------------------------------

_ctx_trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("wlx_trace_id", default="")
_ctx_request_id: contextvars.ContextVar[str] = contextvars.ContextVar("wlx_request_id", default="")
_ctx_tenant_id: contextvars.ContextVar[str] = contextvars.ContextVar("wlx_tenant_id", default="")
_ctx_agent_id: contextvars.ContextVar[str] = contextvars.ContextVar("wlx_agent_id", default="")


def set_correlation_context(
    *,
    trace_id: str = "",
    request_id: str = "",
    tenant_id: str = "",
    agent_id: str = "",
) -> None:
    if trace_id:
        _ctx_trace_id.set(trace_id)
    if request_id:
        _ctx_request_id.set(request_id)
    if tenant_id:
        _ctx_tenant_id.set(tenant_id)
    if agent_id:
        _ctx_agent_id.set(agent_id)


def clear_correlation_context() -> None:
    _ctx_trace_id.set("")
    _ctx_request_id.set("")
    _ctx_tenant_id.set("")
    _ctx_agent_id.set("")


def get_correlation_context() -> Dict[str, str]:
    span = trace.get_current_span()
    sc = span.get_span_context() if span is not None else None
    otel_trace_id = f"{sc.trace_id:032x}" if sc and sc.is_valid else ""
    otel_span_id = f"{sc.span_id:016x}" if sc and sc.is_valid else ""
    return {
        "trace_id": _ctx_trace_id.get() or otel_trace_id,
        "otel_trace_id": otel_trace_id,
        "span_id": otel_span_id,
        "request_id": _ctx_request_id.get(),
        "tenant_id": _ctx_tenant_id.get(),
        "agent_id": _ctx_agent_id.get(),
    }


# ---------------------------------------------------------------------------
# Secret & Sensitive Prompt Redaction
# ---------------------------------------------------------------------------

_SENSITIVE_KEY_TOKENS: Tuple[str, ...] = (
    "authorization",
    "api_key",
    "apikey",
    "secret",
    "password",
    "passwd",
    "token",
    "access_token",
    "refresh_token",
    "private_key",
    "credential",
    "cookie",
    "set-cookie",
    "jwt",
    "svid",
    "prompt",
    "raw_prompt",
    "system_prompt",
    "messages",
    "input_text",
    "completion",
    "ssn",
    "credit_card",
    "card_number",
    "cvv",
)

_SECRET_VALUE_PATTERNS: Tuple[re.Pattern[str], ...] = (
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-._~+/]+=*"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b"),
    re.compile(r"\bgsk_[0-9A-Za-z]{16,}\b"),
    re.compile(r"\bv1\.[A-Za-z0-9\-_]{10,}\.[A-Za-z0-9\-_]{10,}\b"),
    re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"),
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),  # SSN
)


def _is_sensitive_key(key: str) -> bool:
    low = key.lower().replace("-", "_")
    return any(tok in low for tok in _SENSITIVE_KEY_TOKENS)


def redact_text(text: str) -> str:
    """Scrub known secret patterns from arbitrary log strings."""
    if not text:
        return text
    cleaned = text
    for pat in _SECRET_VALUE_PATTERNS:
        cleaned = pat.sub(REDACTED, cleaned)
    return cleaned


def sanitize_log_value(value: Any, *, key: str = "", _depth: int = 0) -> Any:
    """Recursively redact secrets and raw sensitive prompt fields."""
    if key and _is_sensitive_key(key):
        return REDACTED
    if _depth > 6:
        return "[TRUNCATED]"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, Mapping):
        return {
            str(k): sanitize_log_value(v, key=str(k), _depth=_depth + 1)
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple, set)):
        return [sanitize_log_value(item, _depth=_depth + 1) for item in value]
    return redact_text(str(value))


# ---------------------------------------------------------------------------
# Structured JSON Log Formatter
# ---------------------------------------------------------------------------


class StructuredJsonFormatter(logging.Formatter):
    """Formats every log record as strict single-line JSON with stable schema."""

    def __init__(self, *, service_name: str, environment: str) -> None:
        super().__init__()
        self.service_name = service_name
        self.environment = environment

    def format(self, record: logging.LogRecord) -> str:
        ctx = get_correlation_context()
        raw_category = getattr(record, "event_category", EventCategory.SYSTEM.value)
        if isinstance(raw_category, EventCategory):
            category = raw_category.value
        else:
            category = str(raw_category or EventCategory.SYSTEM.value)
        if category not in EventCategory._value2member_map_:
            category = EventCategory.SYSTEM.value

        raw_attrs = getattr(record, "event_attributes", None)
        attrs = sanitize_log_value(raw_attrs) if isinstance(raw_attrs, Mapping) else {}

        tenant_id = str(getattr(record, "tenant_id", "") or ctx["tenant_id"] or "")
        agent_id = str(getattr(record, "agent_id", "") or ctx["agent_id"] or "")

        payload: Dict[str, Any] = {
            "schema_version": LOG_SCHEMA_VERSION,
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat().replace("+00:00", "Z"),
            "severity": record.levelname,
            "service": self.service_name,
            "environment": self.environment,
            "logger": record.name,
            "event_category": category,
            "event_name": str(getattr(record, "event_name", "") or record.funcName or "log"),
            "message": redact_text(record.getMessage()),
            "trace_id": str(getattr(record, "trace_id", "") or ctx["trace_id"] or ""),
            "otel_trace_id": ctx["otel_trace_id"],
            "span_id": ctx["span_id"],
            "request_id": str(getattr(record, "request_id", "") or ctx["request_id"] or ""),
            "tenant_id": tenant_id,
            "agent_id": agent_id,
            "attributes": attrs,
        }
        if record.exc_info:
            payload["exception"] = redact_text(self.formatException(record.exc_info))
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


def log_event(
    logger: logging.Logger,
    *,
    level: int = logging.INFO,
    category: EventCategory,
    event_name: str,
    message: str,
    attributes: Optional[Mapping[str, Any]] = None,
    tenant_id: str = "",
    agent_id: str = "",
    trace_id: str = "",
    request_id: str = "",
) -> None:
    """Emit a structured JSON event with explicit category and sanitized attributes."""
    logger.log(
        level,
        message,
        extra={
            "event_category": category.value,
            "event_name": event_name,
            "event_attributes": dict(attributes or {}),
            "tenant_id": tenant_id,
            "agent_id": agent_id,
            "trace_id": trace_id,
            "request_id": request_id,
        },
    )


# ---------------------------------------------------------------------------
# Process-Wide OpenTelemetry Provider & Metrics Registry
# ---------------------------------------------------------------------------

_LOCK = threading.Lock()
_INITIALIZED = False
_SPAN_EXPORTER: Optional[InMemorySpanExporter] = None
_METRIC_READER: Optional[InMemoryMetricReader] = None
_PROPAGATOR = TraceContextTextMapPropagator()


class WalmerklxMetrics:
    """Standardized OpenTelemetry instruments for all 14 required signals."""

    def __init__(self, meter: metrics.Meter) -> None:
        self.meter = meter
        self.requests_total = meter.create_counter(
            "walmerklx.requests.total",
            unit="1",
            description="Total HTTP requests handled (request rate)",
        )
        self.policy_decisions_total = meter.create_counter(
            "walmerklx.policy.decisions.total",
            unit="1",
            description="Total policy authorization decisions (allow/deny rate)",
        )
        self.policy_latency_ms = meter.create_histogram(
            "walmerklx.policy.latency.ms",
            unit="ms",
            description="Policy evaluation latency in milliseconds",
        )
        self.model_latency_ms = meter.create_histogram(
            "walmerklx.model.latency.ms",
            unit="ms",
            description="LLM model gateway latency in milliseconds",
        )
        self.tool_latency_ms = meter.create_histogram(
            "walmerklx.tool.latency.ms",
            unit="ms",
            description="Tool gateway invocation latency in milliseconds",
        )
        self.errors_total = meter.create_counter(
            "walmerklx.errors.total",
            unit="1",
            description="Total error responses and exceptions (error rate)",
        )
        self.queue_depth = meter.create_up_down_counter(
            "walmerklx.queue.depth",
            unit="1",
            description="Current in-flight queue depth",
        )
        self.model_tokens_total = meter.create_counter(
            "walmerklx.model.tokens.total",
            unit="1",
            description="LLM tokens consumed by tenant, agent, model, and token type",
        )
        self.model_cost_usd = meter.create_counter(
            "walmerklx.model.cost.usd",
            unit="USD",
            description="Estimated LLM cost in USD by tenant and agent",
        )
        self.circuit_breaker_trips_total = meter.create_counter(
            "walmerklx.circuit_breaker.trips.total",
            unit="1",
            description="Total circuit-breaker trips",
        )
        self.sandbox_timeouts_total = meter.create_counter(
            "walmerklx.sandbox.timeouts.total",
            unit="1",
            description="Total tool sandbox execution timeouts",
        )
        self.prompt_injection_total = meter.create_counter(
            "walmerklx.security.prompt_injection.total",
            unit="1",
            description="Total prompt-injection detections",
        )
        self.dlp_detections_total = meter.create_counter(
            "walmerklx.security.dlp.total",
            unit="1",
            description="Total DLP detections",
        )
        self.human_approval_latency_ms = meter.create_histogram(
            "walmerklx.human_approval.latency.ms",
            unit="ms",
            description="Latency for human approval decisions in milliseconds",
        )
        self.unauthenticated_tool_calls_total = meter.create_counter(
            "walmerklx.security.unauthenticated_tool_calls.total",
            unit="1",
            description="Unauthenticated tool call attempts (SLO target: 0)",
        )
        self.privileged_actions_audited_total = meter.create_counter(
            "walmerklx.audit.privileged_actions.total",
            unit="1",
            description="Privileged actions written to audit ledger (SLO target: 100%)",
        )

    def instrument_names(self) -> Tuple[str, ...]:
        return REQUIRED_METRICS


_METRICS: Optional[WalmerklxMetrics] = None
_SERVICE_NAME: str = "walmerklx-platform"


def configure_observability(
    *,
    service_name: str,
    service_version: str = "1.0.0",
    environment: Optional[str] = None,
    configure_logging: bool = True,
) -> WalmerklxMetrics:
    """Initialize vendor-neutral OpenTelemetry tracing, metrics, and JSON logging."""
    global _INITIALIZED, _SPAN_EXPORTER, _METRIC_READER, _METRICS, _SERVICE_NAME

    env = environment or os.getenv("WALMERKLX_ENV", "development").strip() or "development"
    with _LOCK:
        _SERVICE_NAME = service_name
        if not _INITIALIZED:
            resource = Resource.create(
                {
                    "service.name": service_name,
                    "service.version": service_version,
                    "deployment.environment": env,
                    "telemetry.sdk.language": "python",
                    "telemetry.vendor_neutral": True,
                }
            )
            _SPAN_EXPORTER = InMemorySpanExporter()
            tracer_provider = TracerProvider(resource=resource)
            tracer_provider.add_span_processor(SimpleSpanProcessor(_SPAN_EXPORTER))
            trace.set_tracer_provider(tracer_provider)

            _METRIC_READER = InMemoryMetricReader()
            meter_provider = MeterProvider(resource=resource, metric_readers=[_METRIC_READER])
            metrics.set_meter_provider(meter_provider)

            _METRICS = WalmerklxMetrics(metrics.get_meter("walmerklx.observability", service_version))
            _INITIALIZED = True

    if configure_logging:
        _install_json_logging(service_name=service_name, environment=env)

    assert _METRICS is not None
    return _METRICS


def _install_json_logging(*, service_name: str, environment: str) -> None:
    root = logging.getLogger()
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    root.setLevel(getattr(logging, level_name, logging.INFO))
    formatter = StructuredJsonFormatter(service_name=service_name, environment=environment)
    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        root.addHandler(handler)
    else:
        for handler in root.handlers:
            handler.setFormatter(formatter)


def get_metrics() -> WalmerklxMetrics:
    global _METRICS
    if _METRICS is None:
        return configure_observability(service_name=_SERVICE_NAME, configure_logging=False)
    return _METRICS


def get_tracer(name: str = "walmerklx") -> trace.Tracer:
    if not _INITIALIZED:
        configure_observability(service_name=_SERVICE_NAME, configure_logging=False)
    return trace.get_tracer(name)


def get_finished_spans() -> List[Any]:
    """Return in-memory exported spans for diagnostics and verification."""
    if _SPAN_EXPORTER is None:
        return []
    return list(_SPAN_EXPORTER.get_finished_spans())


def reset_in_memory_spans() -> None:
    if _SPAN_EXPORTER is not None:
        _SPAN_EXPORTER.clear()


# ---------------------------------------------------------------------------
# W3C Trace Context Propagation & Standardized Spans
# ---------------------------------------------------------------------------


def extract_trace_context(headers: Mapping[str, str]):
    carrier = {k.lower(): v for k, v in headers.items()}
    return _PROPAGATOR.extract(carrier=carrier)


def inject_trace_headers(headers: Dict[str, str]) -> Dict[str, str]:
    _PROPAGATOR.inject(carrier=headers)
    return headers


@contextmanager
def trace_span(
    span_name: str,
    *,
    kind: SpanKind = SpanKind.INTERNAL,
    attributes: Optional[Mapping[str, Any]] = None,
    parent_context: Any = None,
) -> Iterator[Span]:
    """Create a correlated OpenTelemetry span with sanitized attributes."""
    tracer = get_tracer("walmerklx.observability")
    clean_attrs: Dict[str, Any] = {}
    if attributes:
        for k, v in attributes.items():
            if _is_sensitive_key(k):
                continue
            if isinstance(v, (bool, int, float, str)):
                clean_attrs[k] = redact_text(v) if isinstance(v, str) else v
            elif v is not None:
                clean_attrs[k] = redact_text(str(v))

    ctx = get_correlation_context()
    if ctx["request_id"] and "walmerklx.request_id" not in clean_attrs:
        clean_attrs["walmerklx.request_id"] = ctx["request_id"]
    if ctx["tenant_id"] and "walmerklx.tenant_id" not in clean_attrs:
        clean_attrs["walmerklx.tenant_id"] = ctx["tenant_id"]

    with tracer.start_as_current_span(
        span_name,
        context=parent_context,
        kind=kind,
        attributes=clean_attrs,
    ) as span:
        try:
            yield span
        except Exception as exc:
            span.set_status(Status(StatusCode.ERROR, redact_text(str(exc))))
            span.record_exception(exc)
            raise


# ---------------------------------------------------------------------------
# Convenience Signal Recorders
# ---------------------------------------------------------------------------


def record_policy_decision(*, decision: str, latency_ms: float, tenant_id: str, policy_version: str = "default") -> None:
    m = get_metrics()
    norm = decision.upper()
    m.policy_decisions_total.add(1, {"decision": norm, "tenant_id": tenant_id, "policy_version": policy_version})
    m.policy_latency_ms.record(max(0.0, latency_ms), {"decision": norm, "tenant_id": tenant_id})


def record_model_invocation(
    *,
    tenant_id: str,
    agent_id: str,
    provider: str,
    model: str,
    latency_ms: float,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cost_usd: float = 0.0,
) -> None:
    m = get_metrics()
    m.model_latency_ms.record(max(0.0, latency_ms), {"provider": provider, "model": model, "tenant_id": tenant_id})
    if input_tokens > 0:
        m.model_tokens_total.add(
            input_tokens,
            {"tenant_id": tenant_id, "agent_id": agent_id, "model": model, "token_type": "input"},
        )
    if output_tokens > 0:
        m.model_tokens_total.add(
            output_tokens,
            {"tenant_id": tenant_id, "agent_id": agent_id, "model": model, "token_type": "output"},
        )
    if cost_usd > 0:
        m.model_cost_usd.add(cost_usd, {"tenant_id": tenant_id, "agent_id": agent_id, "model": model})


def record_tool_invocation(
    *,
    tenant_id: str,
    agent_id: str,
    tool_name: str,
    category: str = "general",
    latency_ms: float,
    timed_out: bool = False,
) -> None:
    m = get_metrics()
    m.tool_latency_ms.record(max(0.0, latency_ms), {"tool_name": tool_name, "category": category, "tenant_id": tenant_id})
    if timed_out:
        m.sandbox_timeouts_total.add(1, {"tenant_id": tenant_id, "agent_id": agent_id, "tool_name": tool_name})


def record_circuit_breaker_trip(*, service: str, target: str) -> None:
    get_metrics().circuit_breaker_trips_total.add(1, {"service": service, "target": target})


def record_prompt_injection(*, tenant_id: str, agent_id: str, action: str = "blocked") -> None:
    get_metrics().prompt_injection_total.add(1, {"tenant_id": tenant_id, "agent_id": agent_id, "action": action})


def record_dlp_detection(*, tenant_id: str, rule_type: str = "generic", action: str = "redacted", count: int = 1) -> None:
    if count > 0:
        get_metrics().dlp_detections_total.add(count, {"tenant_id": tenant_id, "rule_type": rule_type, "action": action})


def record_human_approval_latency(*, tenant_id: str, action: str, outcome: str, latency_ms: float) -> None:
    get_metrics().human_approval_latency_ms.record(
        max(0.0, latency_ms),
        {"tenant_id": tenant_id, "action": action, "outcome": outcome},
    )


def record_queue_depth_delta(*, service: str, queue: str, delta: int) -> None:
    get_metrics().queue_depth.add(delta, {"service": service, "queue": queue})


def record_unauthenticated_tool_call(*, tenant_id: str = "unknown", tool_name: str = "unknown") -> None:
    get_metrics().unauthenticated_tool_calls_total.add(1, {"tenant_id": tenant_id, "tool_name": tool_name})


def record_privileged_action_audited(*, tenant_id: str, event_type: str) -> None:
    get_metrics().privileged_actions_audited_total.add(1, {"tenant_id": tenant_id, "event_type": event_type})


# ---------------------------------------------------------------------------
# Prometheus Text Rendering & Diagnostics Snapshot
# ---------------------------------------------------------------------------


def _prom_name(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", name)


def _format_labels(attrs: Optional[Mapping[str, Any]]) -> str:
    if not attrs:
        return ""
    pairs = []
    for k in sorted(attrs.keys()):
        v = str(attrs[k]).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
        pairs.append(f'{_prom_name(str(k))}="{v}"')
    return "{" + ",".join(pairs) + "}" if pairs else ""


def render_otel_metrics_prometheus() -> str:
    """Serialize current OpenTelemetry SDK metrics in Prometheus text exposition format."""
    if _METRIC_READER is None:
        return ""
    data = _METRIC_READER.get_metrics_data()
    if data is None:
        return ""

    lines: List[str] = []
    seen_help: set[str] = set()
    for rm in data.resource_metrics:
        for sm in rm.scope_metrics:
            for metric in sm.metrics:
                pname = _prom_name(metric.name)
                if pname not in seen_help:
                    desc = (metric.description or "").replace("\n", " ")
                    lines.append(f"# HELP {pname} {desc}")
                    mtype = "histogram" if hasattr(metric.data, "data_points") and metric.data.data_points and hasattr(metric.data.data_points[0], "sum") and hasattr(metric.data.data_points[0], "bucket_counts") else "counter"
                    lines.append(f"# TYPE {pname} {mtype}")
                    seen_help.add(pname)
                for dp in metric.data.data_points:
                    labels = _format_labels(dp.attributes)
                    if hasattr(dp, "bucket_counts"):
                        count_val = getattr(dp, "count", 0)
                        sum_val = getattr(dp, "sum", 0.0)
                        lines.append(f"{pname}_count{labels} {count_val}")
                        lines.append(f"{pname}_sum{labels} {sum_val:.4f}")
                    elif hasattr(dp, "value"):
                        lines.append(f"{pname}{labels} {getattr(dp, 'value', 0)}")
    return "\n".join(lines) + ("\n" if lines else "")


def get_observability_snapshot() -> Dict[str, Any]:
    """Return a structured summary of collected OpenTelemetry metrics & trace catalog."""
    metric_points: Dict[str, int] = {}
    if _METRIC_READER is not None:
        data = _METRIC_READER.get_metrics_data()
        if data is not None:
            for rm in data.resource_metrics:
                for sm in rm.scope_metrics:
                    for metric in sm.metrics:
                        metric_points[metric.name] = metric_points.get(metric.name, 0) + len(metric.data.data_points)
    return {
        "schema_version": LOG_SCHEMA_VERSION,
        "vendor_neutral": True,
        "standard": "OpenTelemetry",
        "otlp_endpoint": os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", ""),
        "required_metrics": list(REQUIRED_METRICS),
        "required_trace_spans": list(REQUIRED_TRACE_SPANS),
        "event_categories": [c.value for c in EventCategory],
        "recorded_metric_series": metric_points,
        "exported_spans_count": len(get_finished_spans()),
    }
