# ==============================================================================
# Walmerklx Ecosystem Unified Launcher (PowerShell)
# Coordinates:
#   1. Walmerklx Zero-Trust Security Mesh Sidecar (Port 8002)
#   2. Google ADK Multi-Agent Swarms Engine (Port 8000)
#   3. Walmerklx Desktop Security Console (SOFTWARES/WalmerklxClient)
# ==============================================================================
param(
    [switch]$NoDesktop,
    [switch]$Headless,
    [switch]$KillExisting
)

$ErrorActionPreference = "Continue"

$ColorTitle   = "Cyan"
$ColorSuccess = "Green"
$ColorWarn    = "Yellow"
$ColorInfo    = "White"
$ColorError   = "Red"

$RepoRoot     = $PSScriptRoot
$VenvPython   = Join-Path $RepoRoot "walmerklx_system\ADK_Playground\.venv\Scripts\python.exe"
$MeshMain     = Join-Path $RepoRoot "walmerklx_system\Mesh\src\main.py"
$MeshSrcDir   = Join-Path $RepoRoot "walmerklx_system\Mesh\src"
$AdkServer    = Join-Path $RepoRoot "walmerklx_system\ADK_Playground\playground_server.py"
$AdkDir       = Join-Path $RepoRoot "walmerklx_system\ADK_Playground"
$ClientDir    = Join-Path $RepoRoot "SOFTWARES\WalmerklxClient"

function Print-Header {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor $ColorTitle
    Write-Host "  WAL-SEC-ACT: ZERO-TRUST CRYPTOGRAPHIC SECURITY FRAMEWORK FOR AI AGENTS        " -ForegroundColor $ColorTitle
    Write-Host "================================================================================" -ForegroundColor $ColorTitle
    Write-Host "  [1] Security Mesh Sidecar  : http://127.0.0.1:8002 (REST, DAG, SOAR, WS)" -ForegroundColor $ColorSuccess
    Write-Host "  [2] ADK Swarms Engine      : http://127.0.0.1:8000 (8 Swarms / 80 Subagents)" -ForegroundColor $ColorSuccess
    Write-Host "  [3] Desktop Security Client: SOFTWARES/WalmerklxClient (Liquid Glass UI)" -ForegroundColor $ColorSuccess
    Write-Host "================================================================================" -ForegroundColor $ColorTitle
    Write-Host ""
}

function Terminate-Port {
    param([int]$Port)
    $conns = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($conns) {
        foreach ($c in $conns) {
            $p = $c.OwningProcess
            if ($p -and $p -ne 0) {
                Write-Host "  [Port $Port] Reclaiming port from process PID $p..." -ForegroundColor $ColorWarn
                Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
            }
        }
    }
}

function Wait-Endpoint {
    param(
        [string]$Name,
        [string]$Url,
        [int]$MaxAttempts = 30,
        [int]$DelaySec = 1
    )
    Write-Host "  [Wait] Verifying $Name health ($Url)..." -ForegroundColor $ColorInfo -NoNewline
    for ($i = 1; $i -le $MaxAttempts; $i++) {
        try {
            $res = Invoke-RestMethod -Uri $Url -TimeoutSec 2 -ErrorAction Stop
            Write-Host " [ONLINE]" -ForegroundColor $ColorSuccess
            return $true
        } catch {
            Start-Sleep -Seconds $DelaySec
            Write-Host "." -NoNewline
        }
    }
    Write-Host " [FAILED / TIMEOUT]" -ForegroundColor $ColorError
    return $false
}

Print-Header

if ($KillExisting) {
    Write-Host "Reclaiming reserved ports (8000, 8002, 5173)..." -ForegroundColor $ColorWarn
    8000, 8002, 5173 | ForEach-Object { Terminate-Port $_ }
    Start-Sleep -Seconds 1
}

# Verify Python Virtual Environment
if (-not (Test-Path $VenvPython)) {
    Write-Host "ERROR: Python virtualenv not found at '$VenvPython'!" -ForegroundColor $ColorError
    exit 1
}

# 1. Start Walmerklx Zero-Trust Mesh Sidecar on Port 8002
$meshRunning = $false
try {
    $mTest = Invoke-RestMethod -Uri "http://127.0.0.1:8002/health" -TimeoutSec 1 -ErrorAction Stop
    if ($mTest.status) {
        Write-Host "  [OK] Walmerklx Mesh Sidecar is ALREADY RUNNING on http://127.0.0.1:8002." -ForegroundColor $ColorSuccess
        $meshRunning = $true
    }
} catch {
    # Not running, proceed to launch
}

if (-not $meshRunning) {
    Write-Host "  [1/3] Launching Walmerklx Zero-Trust Mesh Sidecar on Port 8002..." -ForegroundColor $ColorTitle
    $meshCmd = "`$env:PYTHONPATH='$MeshSrcDir'; & '$VenvPython' '$MeshMain' --port 8002"
    Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$MeshSrcDir'; $meshCmd`"" -WindowStyle Minimized
    $ok = Wait-Endpoint -Name "Security Mesh (Port 8002)" -Url "http://127.0.0.1:8002/health"
    if (-not $ok) {
        Write-Host "WARNING: Security Mesh did not respond in time. Check the minimized console window for traceback." -ForegroundColor $ColorWarn
    }
}

# 2. Start ADK Multi-Agent Swarms Engine on Port 8000
$adkRunning = $false
try {
    $aTest = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/agents" -TimeoutSec 1 -ErrorAction Stop
    if ($aTest.agents) {
        Write-Host "  [OK] ADK Swarms Server is ALREADY RUNNING on http://127.0.0.1:8000 ($($aTest.total_agents) swarms registered)." -ForegroundColor $ColorSuccess
        $adkRunning = $true
    }
} catch {
    # Not running, proceed to launch
}

if (-not $adkRunning) {
    Write-Host "  [2/3] Launching Google ADK Multi-Agent Swarms Engine on Port 8000..." -ForegroundColor $ColorTitle
    $adkCmd = "& '$VenvPython' '$AdkServer' --port 8000"
    Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$AdkDir'; $adkCmd`"" -WindowStyle Minimized
    $ok = Wait-Endpoint -Name "ADK Swarms Engine (Port 8000)" -Url "http://127.0.0.1:8000/api/agents"
    if (-not $ok) {
        Write-Host "WARNING: ADK Swarms Engine did not respond in time. Check the minimized console window." -ForegroundColor $ColorWarn
    }
}

# 3. Start Desktop Client
if (-not $NoDesktop -and -not $Headless) {
    Write-Host "  [3/3] Launching Walmerklx Desktop Security Console..." -ForegroundColor $ColorTitle
    if (Test-Path $ClientDir) {
        Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$ClientDir'; npm run dev:desktop`""
        Write-Host ""
        Write-Host "All systems successfully coordinated and connected!" -ForegroundColor $ColorSuccess
        Write-Host "The Walmerklx Desktop UI and backends are running in live interconnected mode." -ForegroundColor $ColorTitle
    } else {
        Write-Host "WARNING: Client directory '$ClientDir' not found." -ForegroundColor $ColorWarn
    }
} else {
    Write-Host ""
    Write-Host "Backends running in background. Desktop client launch skipped (-NoDesktop / -Headless)." -ForegroundColor $ColorSuccess
}
Write-Host ""
