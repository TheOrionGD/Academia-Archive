# ==============================================================================
# Walmerklx — 10-Service Ecosystem Startup Script (Local / Docker / Kubernetes)
#
# Usage:
#   .\start.ps1 -Mode Local
#   .\start.ps1 -Mode Local -NoDesktop
#   .\start.ps1 -Mode Docker
#   .\start.ps1 -Mode Docker -Profile security
#   .\start.ps1 -Mode Docker -EnvName staging
#   .\start.ps1 -Mode Kubernetes
#   .\start.ps1 -ValidateOnly
# ==============================================================================
param(
    [ValidateSet("Local", "Docker", "Kubernetes")]
    [string]$Mode = "Local",
    [ValidateSet("development", "local-production", "staging", "production")]
    [string]$EnvName = "development",
    [string]$Profile = "",
    [switch]$NoDesktop,
    [switch]$KillExisting,
    [switch]$ValidateOnly
)

$ErrorActionPreference = "Stop"
$RepoRoot = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
$RootEnvFile = Join-Path $RepoRoot ".env"

function Import-RootEnv {
    if (-not (Test-Path $RootEnvFile)) { return }
    foreach ($raw in (Get-Content $RootEnvFile -ErrorAction SilentlyContinue)) {
        $line = "$raw".Trim()
        if ([string]::IsNullOrWhiteSpace($line) -or $line.StartsWith("#") -or -not $line.Contains("=")) { continue }
        $parts = $line -split "=", 2
        $key = $parts[0].Trim()
        $val = $parts[1].Trim()
        if ($key -and -not (Test-Path "Env:$key")) {
            Set-Item -Path "Env:$key" -Value $val
        }
    }
}
Import-RootEnv

$ServiceDefs = @(
    @{ Name = "walmerklx-identity";           Dir = "walmerklx-identity";           Entry = "main.py"; Port = 8101 },
    @{ Name = "walmerklx-policy";             Dir = "walmerklx-policy";             Entry = "main.py"; Port = 8102 },
    @{ Name = "walmerklx-audit";              Dir = "walmerklx-audit";              Entry = "main.py"; Port = 8106 },
    @{ Name = "walmerklx-telemetry";          Dir = "walmerklx-telemetry";          Entry = "main.py"; Port = 8107 },
    @{ Name = "walmerklx-tool-gateway";       Dir = "walmerklx-tool-gateway";       Entry = "main.py"; Port = 8104 },
    @{ Name = "walmerklx-model-gateway";      Dir = "walmerklx-model-gateway";      Entry = "main.py"; Port = 8105 },
    @{ Name = "walmerklx-agent-orchestrator"; Dir = "walmerklx-agent-orchestrator"; Entry = "main.py"; Port = 8103 },
    @{ Name = "walmerklx-admin-api";          Dir = "walmerklx-admin-api";          Entry = "main.py"; Port = 8108 },
    @{ Name = "walmerklx-gateway";            Dir = "walmerklx-gateway";            Entry = "main.py"; Port = 8100 }
)

$KnownDevSecrets = @(
    "dev-secret", "development", "changeme", "test-secret",
    "walmerklx-dev-secret", "local-dev-secret",
    "test-secret-key-at-least-32-characters-long"
)

function Fail-Startup { param([string]$Message) Write-Host "[ERROR] $Message" -ForegroundColor Red; exit 1 }

function Show-LlmDiagnostic {
    $hasGemini = -not [string]::IsNullOrWhiteSpace("$($env:GEMINI_API_KEY)$($env:GOOGLE_API_KEY)$($env:GOOGLE_GENAI_API_KEY)")
    $hasGroq = -not [string]::IsNullOrWhiteSpace("$($env:GROQ_API_KEY)")
    Write-Host ("LLM Status -> Gemini key: {0} | Groq key: {1} (Key values: never printed)" -f `
        $(if ($hasGemini) { "present" } else { "missing" }), `
        $(if ($hasGroq) { "present" } else { "missing" })) -ForegroundColor Gray
}

function Stop-PortListener {
    param([int]$Port)
    $conns = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        if ($c.OwningProcess -and $c.OwningProcess -ne 0) {
            Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
        }
    }
}

function Wait-HttpOk {
    param([string]$Url, [int]$TimeoutSeconds = 30)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) { return $true }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Test-EnvironmentConfig {
    param([string]$TargetEnv)
    $env:WALMERKLX_ENV = $TargetEnv

    foreach ($svc in $ServiceDefs) {
        $svcEntry = Join-Path (Join-Path $RepoRoot $svc.Dir) $svc.Entry
        if (-not (Test-Path $svcEntry)) { Fail-Startup "Missing service entrypoint for $($svc.Name): $svcEntry" }
    }
    if (-not (Test-Path (Join-Path $RepoRoot "walmerklx-console\package.json"))) {
        Fail-Startup "Missing walmerklx-console/package.json"
    }

    if ($TargetEnv -in @("staging", "production")) {
        $mockVal = "$($env:MOCK_LLM)".Trim().ToLowerInvariant()
        if ($mockVal -in @("1", "true", "yes", "on")) {
            Fail-Startup "MOCK_LLM='$($env:MOCK_LLM)' is forbidden in $TargetEnv."
        }
        $env:MOCK_LLM = "0"

        if ("$($env:INTEGRATION_TEST)".Trim().ToUpperInvariant() -in @("TRUE", "1")) {
            Fail-Startup "INTEGRATION_TEST is forbidden in $TargetEnv."
        }

        $secret = "$($env:WALMERKLX_AUTH_SECRET)".Trim()
        if ([string]::IsNullOrWhiteSpace($secret) -or $secret.Length -lt 32) {
            Fail-Startup "WALMERKLX_AUTH_SECRET (>=32 chars) is required for $TargetEnv."
        }
        if ($KnownDevSecrets -contains $secret.ToLowerInvariant() -or $secret.ToLowerInvariant().StartsWith("dev-") -or $secret.ToLowerInvariant().StartsWith("ci-dast-ephemeral-")) {
            Fail-Startup "Refusing to start $TargetEnv with a development/test WALMERKLX_AUTH_SECRET."
        }

        $cors = "$($env:WALMERKLX_CORS_ORIGINS)".Trim()
        if ([string]::IsNullOrWhiteSpace($cors) -or $cors -eq "*" -or $cors.Split(",") -contains "*") {
            Fail-Startup "Explicit non-wildcard WALMERKLX_CORS_ORIGINS is required for $TargetEnv."
        }

        if ([string]::IsNullOrWhiteSpace("$($env:SPIFFE_ENDPOINT_SOCKET)")) {
            Fail-Startup "SPIFFE_ENDPOINT_SOCKET is required for walmerklx-identity in $TargetEnv."
        }

        $hasLlm = -not [string]::IsNullOrWhiteSpace("$($env:GEMINI_API_KEY)$($env:GOOGLE_API_KEY)$($env:GOOGLE_GENAI_API_KEY)$($env:GROQ_API_KEY)")
        if (-not $hasLlm) {
            Fail-Startup "At least one live LLM API key (GEMINI_API_KEY, GOOGLE_API_KEY, or GROQ_API_KEY) is required in $TargetEnv."
        }

        foreach ($varName in @("WALMERKLX_REDIS_URL", "WALMERKLX_EVENT_BUS_URL")) {
            $u = "$((Get-Item "Env:$varName" -ErrorAction SilentlyContinue).Value)".Trim().ToLowerInvariant()
            if ($u -and ($u.StartsWith("redis://") -or $u.StartsWith("kafka://") -or $u.StartsWith("redpanda://"))) {
                Fail-Startup "Plaintext $varName is forbidden in $TargetEnv; TLS is required."
            }
        }
    } else {
        if (-not $env:WALMERKLX_AUTH_SECRET) { $env:WALMERKLX_AUTH_SECRET = "dev-local-only-not-for-production-32bytes" }
        if (-not $env:WALMERKLX_CORS_ORIGINS) { $env:WALMERKLX_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://127.0.0.1:8109" }
    }
}

if ($EnvName -in @("staging", "production") -and $Mode -eq "Local") {
    $Mode = "Docker"
}

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  Walmerklx Startup | Mode: $Mode | Env: $EnvName" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan

Test-EnvironmentConfig -TargetEnv $EnvName
Show-LlmDiagnostic

$InfraCompose = Join-Path $RepoRoot "deploy\docker-compose.infrastructure.yml"
$AppCompose   = Join-Path $RepoRoot "deploy\docker-compose.yml"
$K8sDir       = Join-Path $RepoRoot "deploy\kubernetes"

if ($Mode -eq "Docker") {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Fail-Startup "Docker CLI not found in PATH." }
    $null = & docker info 2>&1
    if ($LASTEXITCODE -ne 0) { Fail-Startup "Docker daemon is not reachable." }
    if (-not (Test-Path $InfraCompose) -or -not (Test-Path $AppCompose)) { Fail-Startup "Missing Compose files in deploy/." }
}
elseif ($Mode -eq "Kubernetes") {
    if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) { Fail-Startup "kubectl CLI not found in PATH." }
    if (-not (Test-Path $K8sDir)) { Fail-Startup "Missing deploy/kubernetes directory." }
    if (-not $ValidateOnly) {
        $null = & kubectl cluster-info 2>&1
        if ($LASTEXITCODE -ne 0) { Fail-Startup "Kubernetes cluster is not reachable. Enable Docker Desktop Kubernetes or run 'kind create cluster --name walmerklx-dev'." }
    }
}

if ($ValidateOnly) {
    Write-Host "[OK] Validation passed for Mode='$Mode', Env='$EnvName', Headless=$NoDesktop." -ForegroundColor Green
    exit 0
}

if ($Mode -eq "Docker") {
    $EnvArgs = if (Test-Path $RootEnvFile) { @("--env-file", $RootEnvFile) } else { @() }
    Write-Host "[1/3] Starting local infrastructure (Postgres, Redis, Redpanda, OTel$(if ($Profile) { ", profile=$Profile" }))..." -ForegroundColor Green
    if ($Profile) {
        & docker compose @EnvArgs -f $InfraCompose --profile $Profile up -d
    } else {
        & docker compose @EnvArgs -f $InfraCompose up -d
    }
    if ($LASTEXITCODE -ne 0) { Fail-Startup "Infrastructure compose up failed." }

    Write-Host "[2/3] Starting Walmerklx application stack..." -ForegroundColor Green
    if ($NoDesktop) {
        $svcs = @($ServiceDefs | ForEach-Object { $_.Name }) + @("otel-collector")
        & docker compose @EnvArgs -f $AppCompose up -d @svcs
    } else {
        & docker compose @EnvArgs -f $AppCompose up -d
    }
    if ($LASTEXITCODE -ne 0) { Fail-Startup "Application compose up failed." }

    Write-Host "[3/3] Stack status:" -ForegroundColor Green
    & docker compose @EnvArgs -f $AppCompose ps
    exit 0
}

if ($Mode -eq "Kubernetes") {
    Write-Host "[1/2] Applying deploy/kubernetes manifests..." -ForegroundColor Green
    & kubectl apply -k $K8sDir
    if ($LASTEXITCODE -ne 0) { Fail-Startup "kubectl apply failed." }
    Write-Host "[2/2] Pods in namespace walmerklx:" -ForegroundColor Green
    & kubectl get pods -n walmerklx
    exit 0
}

# Mode -eq "Local"
$VenvPython = Join-Path $RepoRoot "walmerklx-agent-orchestrator\.venv\Scripts\python.exe"
$PythonExe = if (Test-Path $VenvPython) { $VenvPython } else { (Get-Command python -ErrorAction SilentlyContinue).Source }
if (-not $PythonExe) { Fail-Startup "Python interpreter not found." }

if ($KillExisting) { foreach ($svc in $ServiceDefs) { Stop-PortListener -Port $svc.Port } }

$SharedPythonPath = (@($RepoRoot, (Join-Path $RepoRoot "walmerklx_platform")) + ($ServiceDefs | ForEach-Object { Join-Path $RepoRoot $_.Dir })) -join ";"
$idx = 0
$total = $ServiceDefs.Count + ($(if ($NoDesktop) { 0 } else { 1 }))
foreach ($svc in $ServiceDefs) {
    $idx++
    $svcDir = Join-Path $RepoRoot $svc.Dir
    $cmd = "`$env:WALMERKLX_ENV='$EnvName'; `$env:WALMERKLX_AUTH_SECRET='$($env:WALMERKLX_AUTH_SECRET)'; `$env:WALMERKLX_CORS_ORIGINS='$($env:WALMERKLX_CORS_ORIGINS)'; `$env:PYTHONPATH='$SharedPythonPath'; Set-Location '$svcDir'; & '$PythonExe' -m uvicorn main:app --host 127.0.0.1 --port $($svc.Port)"
    Write-Host "[$idx/$total] Starting $($svc.Name) on :$($svc.Port)..." -ForegroundColor Green
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $cmd | Out-Null
}
foreach ($svc in $ServiceDefs) {
    $ready = Wait-HttpOk -Url "http://127.0.0.1:$($svc.Port)/health" -TimeoutSeconds 25
    Write-Host ("  {0,-28} :{1} /health -> {2}" -f $svc.Name, $svc.Port, $(if ($ready) { "OK" } else { "NOT READY" })) -ForegroundColor $(if ($ready) { "Green" } else { "Yellow" })
}
if (-not $NoDesktop) {
    $idx++
    Write-Host "[$idx/$total] Starting walmerklx-console..." -ForegroundColor Green
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$(Join-Path $RepoRoot "walmerklx-console")'; npm run dev:desktop" | Out-Null
}
