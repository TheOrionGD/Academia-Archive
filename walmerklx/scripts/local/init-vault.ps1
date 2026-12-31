# ==============================================================================
# Walmerklx — Idempotent Local Vault OSS Transit Bootstrap (Dev / Private Staging)
#
# Enables the Transit secrets engine and creates the local signing key:
#   walmerklx-staging-signing
#
# SECURITY: For local development / private staging ONLY. Not a cloud HSM.
# Never commit VAULT_TOKEN or use this token in production.
# ==============================================================================
param(
    [string]$ContainerName = "deploy-vault-1",
    [string]$KeyName = "walmerklx-staging-signing"
)

$ErrorActionPreference = "Stop"
$Token = if ($env:VAULT_DEV_ROOT_TOKEN) { $env:VAULT_DEV_ROOT_TOKEN } else { "walmerklx-local-vault-root-dev-only" }

Write-Host "[VaultInit] Checking Vault health in container '$ContainerName'..." -ForegroundColor Cyan
$statusRaw = docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $ContainerName vault status -format=json 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Vault is not healthy or reachable in '$ContainerName'." -ForegroundColor Red
    exit 1
}

# Enable transit engine idempotently
$mounts = docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $ContainerName vault secrets list -format=json | ConvertFrom-Json
if (-not ($mounts.PSObject.Properties.Name -contains "transit/")) {
    Write-Host "[VaultInit] Enabling Transit secrets engine..." -ForegroundColor Green
    docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $ContainerName vault secrets enable transit
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host "[VaultInit] Transit secrets engine already enabled." -ForegroundColor Gray
}

# Create signing key idempotently (ecdsa-p256)
$prevEap = $ErrorActionPreference
$ErrorActionPreference = "Continue"
docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $ContainerName vault read "transit/keys/$KeyName" 1>$null 2>$null
$keyExists = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = $prevEap
if (-not $keyExists) {
    Write-Host "[VaultInit] Creating Transit signing key '$KeyName' (ecdsa-p256)..." -ForegroundColor Green
    docker exec -e "VAULT_ADDR=http://127.0.0.1:8200" -e "VAULT_TOKEN=$Token" $ContainerName vault write -f "transit/keys/$KeyName" type="ecdsa-p256"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host "[VaultInit] Transit signing key '$KeyName' already exists." -ForegroundColor Gray
}

Write-Host "[OK] Local Vault Transit ready with key '$KeyName' (token NOT printed)." -ForegroundColor Green
