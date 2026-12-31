#!/usr/bin/env bash
# Register SPIFFE workload entries for all 9 backend services and agent workers.
# Usage: TRUST_DOMAIN=prod.walmerklx.internal PARENT_ID=spiffe://prod.walmerklx.internal/spire/agent/k8s_psat/... ./registration-entries.sh
set -euo pipefail

TRUST_DOMAIN="${TRUST_DOMAIN:-prod.walmerklx.internal}"
PARENT_ID="${PARENT_ID:?PARENT_ID is required}"

SERVICES=(
  walmerklx-gateway
  walmerklx-identity
  walmerklx-policy
  walmerklx-agent-orchestrator
  walmerklx-tool-gateway
  walmerklx-model-gateway
  walmerklx-audit
  walmerklx-telemetry
  walmerklx-admin-api
)

for svc in "${SERVICES[@]}"; do
  spire-server entry create \
    -parentID "${PARENT_ID}" \
    -spiffeID "spiffe://${TRUST_DOMAIN}/service/${svc}" \
    -selector "k8s:ns:walmerklx" \
    -selector "k8s:sa:${svc}" \
    -ttl 900
done
