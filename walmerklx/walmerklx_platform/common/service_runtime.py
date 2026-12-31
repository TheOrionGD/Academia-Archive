"""Standardized hardened FastAPI runtime factory for Walmerklx services."""

from __future__ import annotations

import logging
import os
import sys
import time
import uuid
from typing import Callable, Dict, Optional

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from opentelemetry.trace import SpanKind

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.observability import (
    EventCategory,
    clear_correlation_context,
    configure_observability,
    extract_trace_context,
    inject_trace_headers,
    log_event,
    render_otel_metrics_prometheus,
    set_correlation_context,
    trace_span,
)
from walmerklx_platform.common.walmerklx_env import get_cors_origins, get_env_name, validate_runtime_config
from walmerklx_platform.common.workload_identity import WorkloadRequestContext, get_trust_domain


def create_service_app(
    *,
    service_name: str,
    description: str,
    version: str = "1.0.0",
    require_llm: bool = False,
    require_spiffe: bool = False,
    readiness_check: Optional[Callable[[], Dict[str, bool]]] = None,
) -> FastAPI:
    """Create a production-hardened FastAPI service with /health, /ready, /metrics."""
    validate_runtime_config(service=service_name, require_llm=require_llm, require_spiffe=require_spiffe)

    otel_metrics = configure_observability(service_name=service_name, service_version=version)
    logger = logging.getLogger(service_name)

    app = FastAPI(title=service_name, description=description, version=version)

    # Strict CORS (wildcard '*' rejected in production by walmerklx_env)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_cors_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    metrics = {
        "requests_total": 0,
        "requests_failed": 0,
        "start_time": time.time(),
    }

    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        ctx = WorkloadRequestContext.from_headers(
            dict(request.headers),
            destination_service=service_name,
            trust_domain=get_trust_domain(),
        )
        parent_ctx = extract_trace_context(dict(request.headers))
        request.state.request_id = ctx.request_id
        request.state.trace_id = ctx.trace_id
        request.state.workload_context = ctx
        set_correlation_context(
            trace_id=ctx.trace_id,
            request_id=ctx.request_id,
            tenant_id=ctx.tenant_id,
            agent_id=ctx.agent_id,
        )
        metrics["requests_total"] += 1
        start = time.perf_counter()
        try:
            with trace_span(
                "walmerklx.user.request",
                kind=SpanKind.SERVER,
                parent_context=parent_ctx,
                attributes={
                    "http.method": request.method,
                    "http.route": request.url.path,
                    "service.name": service_name,
                    "walmerklx.trace_id": ctx.trace_id,
                    "walmerklx.request_id": ctx.request_id,
                },
            ) as span:
                try:
                    response = await call_next(request)
                except Exception as exc:
                    metrics["requests_failed"] += 1
                    otel_metrics.errors_total.add(
                        1,
                        {
                            "service": service_name,
                            "status_class": "5xx",
                            "error_type": type(exc).__name__,
                        },
                    )
                    log_event(
                        logger,
                        level=logging.ERROR,
                        category=EventCategory.HTTP_REQUEST,
                        event_name="http.request.exception",
                        message=f"{request.method} {request.url.path} raised {type(exc).__name__}",
                        attributes={"method": request.method, "path": request.url.path, "error_type": type(exc).__name__},
                    )
                    raise
                status_class = f"{response.status_code // 100}xx"
                span.set_attribute("http.status_code", response.status_code)
                otel_metrics.requests_total.add(
                    1,
                    {
                        "service": service_name,
                        "method": request.method,
                        "route": request.url.path,
                        "status_class": status_class,
                    },
                )
                if response.status_code >= 400:
                    metrics["requests_failed"] += 1
                    otel_metrics.errors_total.add(
                        1,
                        {
                            "service": service_name,
                            "status_class": status_class,
                            "error_type": f"http_{response.status_code}",
                        },
                    )
                for hdr_name, hdr_val in ctx.to_headers().items():
                    response.headers[hdr_name] = hdr_val
                trace_hdrs: Dict[str, str] = {}
                inject_trace_headers(trace_hdrs)
                for hdr_name, hdr_val in trace_hdrs.items():
                    response.headers[hdr_name] = hdr_val
                response.headers["X-Walmerklx-Service"] = service_name
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                log_level = logging.WARNING if response.status_code >= 400 else logging.INFO
                category = EventCategory.AUTHN if response.status_code == 401 else (
                    EventCategory.AUTHZ if response.status_code == 403 else EventCategory.HTTP_REQUEST
                )
                log_event(
                    logger,
                    level=log_level,
                    category=category,
                    event_name="http.request.completed",
                    message=f"{request.method} {request.url.path} {response.status_code}",
                    attributes={
                        "method": request.method,
                        "path": request.url.path,
                        "status_code": response.status_code,
                        "latency_ms": round(elapsed_ms, 3),
                    },
                )
                return response
        finally:
            clear_correlation_context()

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "service": service_name,
            "env": get_env_name(),
            "version": version,
        }

    @app.get("/ready")
    def ready(response: Response):
        checks = readiness_check() if readiness_check else {"runtime": True}
        is_ready = all(checks.values())
        if not is_ready:
            response.status_code = 503
        return {
            "status": "ready" if is_ready else "not_ready",
            "service": service_name,
            "env": get_env_name(),
            "checks": checks,
        }

    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus_metrics():
        uptime = max(0.0, time.time() - metrics["start_time"])
        safe_name = service_name.replace("-", "_")
        base = (
            f"# HELP {safe_name}_requests_total Total HTTP requests handled\n"
            f"# TYPE {safe_name}_requests_total counter\n"
            f"{safe_name}_requests_total {metrics['requests_total']}\n"
            f"# HELP {safe_name}_requests_failed_total Total HTTP error responses (>=400)\n"
            f"# TYPE {safe_name}_requests_failed_total counter\n"
            f"{safe_name}_requests_failed_total {metrics['requests_failed']}\n"
            f"# HELP {safe_name}_uptime_seconds Service uptime in seconds\n"
            f"# TYPE {safe_name}_uptime_seconds gauge\n"
            f"{safe_name}_uptime_seconds {uptime:.2f}\n"
        )
        return base + render_otel_metrics_prometheus()

    return app
