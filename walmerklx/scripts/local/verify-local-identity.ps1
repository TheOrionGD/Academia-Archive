# ==============================================================================
# Walmerklx — Verify Local Vault Transit Signing & SPIRE Health
# ==============================================================================
param(
    [string]$VaultContainer = "deploy-vault-1",
    [string]$SpireContainer = "deploy-spire-server-1",
    [string]$KeyName = "walmerklx-staging-signing"
)

$ErrorActionPreference = "Stop"
$Token = if ($env:VAULT_DEV_ROOT_TOKEN) { $env:VAULT_DEV_ROOT_TOKEN } else { "walmerklx-local-vault-root-dev-only" }

Write-Host "[Verify] Vault Transit sign/verify round-trip for key '$KeyName'..." -ForegroundColor Cyan
$InputB64 = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes("walmerklx-local-smoke-check"))
$SignOut = docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $VaultContainer vault write -format=json "transit/sign/$KeyName" "input=$InputB64" | ConvertFrom-Json
$Sig = $SignOut.data.signature
if (-not $Sig) {
    Write-Host "[ERROR] Vault Transit sign returned empty signature." -ForegroundColor Red
    exit 1
}

$VerifyOut = docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $VaultContainer vault write -format=json "transit/verify/$KeyName" "input=$InputB64" "signature=$Sig" | ConvertFrom-Json
if (-not $VerifyOut.data.valid) {
    Write-Host "[ERROR] Vault Transit verify returned invalid." -ForegroundColor Red
    exit 1
}
Write-Host "[OK] Vault Transit sign & verify PASSED (key_id=$KeyName)." -ForegroundColor Green

Write-Host "[Verify] SPIRE Server healthcheck..." -ForegroundColor Cyan
docker exec $SpireContainer /opt/spire/bin/spire-server healthcheck
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] SPIRE Server healthcheck failed." -ForegroundColor Red
    exit 1
}
Write-Host "[OK] SPIRE Server healthy." -ForegroundColor Green
