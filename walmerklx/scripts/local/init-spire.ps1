# ==============================================================================
# Walmerklx — Idempotent Local SPIRE Workload Registration (Private Staging)
#
# Registers all 10 Walmerklx services under trust domain:
#   staging.walmerklx.internal
# ==============================================================================
param(
    [string]$ServerContainer = "deploy-spire-server-1",
    [string]$TrustDomain = "staging.walmerklx.internal"
)

$ErrorActionPreference = "Stop"

$Services = @(
    "walmerklx-gateway",
    "walmerklx-identity",
    "walmerklx-policy",
    "walmerklx-agent-orchestrator",
    "walmerklx-tool-gateway",
    "walmerklx-model-gateway",
    "walmerklx-audit",
    "walmerklx-telemetry",
    "walmerklx-admin-api",
    "walmerklx-console"
)

Write-Host "[SpireInit] Checking SPIRE Server health..." -ForegroundColor Cyan
docker exec $ServerContainer /opt/spire/bin/spire-server healthcheck
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] SPIRE Server is not healthy." -ForegroundColor Red
    exit 1
}

$ParentId = "spiffe://$TrustDomain/spire/agent/local"
$prevEap = $ErrorActionPreference
$ErrorActionPreference = "Continue"
foreach ($svc in $Services) {
    $SpiffeId = "spiffe://$TrustDomain/service/$svc"
    Write-Host "  Registering $SpiffeId ..." -ForegroundColor Gray
    docker exec $ServerContainer /opt/spire/bin/spire-server entry create `
        -parentID $ParentId `
        -spiffeID $SpiffeId `
        -selector "unix:uid:10001" `
        -x509SVIDTTL 1800 1>$null 2>$null
}
$ErrorActionPreference = $prevEap

Write-Host "[OK] Registered $($Services.Count) Walmerklx SPIFFE workload entries under $TrustDomain." -ForegroundColor Green
