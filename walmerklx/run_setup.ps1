# ==============================================================================
# Walmerklx — Standalone Setup Wizard Application Launcher
# Initializes paths, PKI identity, security policies, and non-fabrication terms
# ==============================================================================
param(
    [switch]$KillExisting,
    [switch]$NoBackends
)

$RepoRoot = $PSScriptRoot

if ($NoBackends) {
    Write-Host "[Setup] Launching Walmerklx Setup Wizard standalone window without backends..." -ForegroundColor Cyan
    $ClientDir = Join-Path $RepoRoot "SOFTWARES\WalmerklxClient"
    Push-Location $ClientDir
    npm run setup
    Pop-Location
} else {
    Write-Host "[Setup] Orchestrating Walmerklx backends and standalone Setup Wizard..." -ForegroundColor Cyan
    & (Join-Path $RepoRoot "run_local.ps1") -Mode setup -KillExisting:$KillExisting
}
