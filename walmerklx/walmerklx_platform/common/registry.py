"""Canonical service registry for Walmerklx production deployment architecture."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ServiceDescriptor:
    name: str
    default_port: int
    env_url_var: str
    trust_zone: str
    description: str


SERVICE_REGISTRY: Dict[str, ServiceDescriptor] = {
    "walmerklx-gateway": ServiceDescriptor(
        name="walmerklx-gateway",
        default_port=8100,
        env_url_var="WALMERKLX_GATEWAY_URL",
        trust_zone="edge",
        description="Single external API Gateway, authn/tenant boundary, header sanitization",
    ),
    "walmerklx-identity": ServiceDescriptor(
        name="walmerklx-identity",
        default_port=8101,
        env_url_var="WALMERKLX_IDENTITY_URL",
        trust_zone="mesh",
        description="DID/SPIFFE identity, capability issuance, delegation, revocation, token verify",
    ),
    "walmerklx-policy": ServiceDescriptor(
        name="walmerklx-policy",
        default_port=8102,
        env_url_var="WALMERKLX_POLICY_URL",
        trust_zone="mesh",
        description="Server-side OPA/DIFC policy evaluation and risk-based authorization",
    ),
    "walmerklx-agent-orchestrator": ServiceDescriptor(
        name="walmerklx-agent-orchestrator",
        default_port=8103,
        env_url_var="WALMERKLX_ORCHESTRATOR_URL",
        trust_zone="compute",
        description="Multi-agent swarm registry and tenant-scoped workflow orchestration",
    ),
    "walmerklx-tool-gateway": ServiceDescriptor(
        name="walmerklx-tool-gateway",
        default_port=8104,
        env_url_var="WALMERKLX_TOOL_GATEWAY_URL",
        trust_zone="execution",
        description="Strict tool allowlist, MCP RPC boundary, and sandboxed execution gateway",
    ),
    "walmerklx-model-gateway": ServiceDescriptor(
        name="walmerklx-model-gateway",
        default_port=8105,
        env_url_var="WALMERKLX_MODEL_GATEWAY_URL",
        trust_zone="execution",
        description="Centralized LLM inference gateway with DLP, guardrails, and token budgets",
    ),
    "walmerklx-audit": ServiceDescriptor(
        name="walmerklx-audit",
        default_port=8106,
        env_url_var="WALMERKLX_AUDIT_URL",
        trust_zone="mesh",
        description="Append-only tenant-scoped cryptographic audit DAG and provenance ledger",
    ),
    "walmerklx-telemetry": ServiceDescriptor(
        name="walmerklx-telemetry",
        default_port=8107,
        env_url_var="WALMERKLX_TELEMETRY_URL",
        trust_zone="observability",
        description="Metrics aggregation, anomaly telemetry, and operator event stream",
    ),
    "walmerklx-admin-api": ServiceDescriptor(
        name="walmerklx-admin-api",
        default_port=8108,
        env_url_var="WALMERKLX_ADMIN_API_URL",
        trust_zone="control-plane",
        description="Privileged admin control plane (SOAR quarantine, tenant policy, kill-switch)",
    ),
    "walmerklx-console": ServiceDescriptor(
        name="walmerklx-console",
        default_port=8109,
        env_url_var="WALMERKLX_CONSOLE_URL",
        trust_zone="client",
        description="Operator console UI only (NOT a security boundary)",
    ),
}


def get_service_url(service_name: str) -> str:
    desc = SERVICE_REGISTRY[service_name]
    override = os.getenv(desc.env_url_var, "").strip()
    if override:
        return override.rstrip("/")
    return f"http://127.0.0.1:{desc.default_port}"
