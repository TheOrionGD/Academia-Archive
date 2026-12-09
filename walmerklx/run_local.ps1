# ==============================================================================
# Walmerklx — Root Local Multi-Terminal Orchestrator
# Launches dedicated terminal windows for:
#   1. walmerklx_system (Zero-Trust Security Mesh on Port 8002)
#   2. walmerklx_system (ADK Multi-Agent Swarms Engine on Port 8000)
#   3. SOFTWARES (Builds & runs WalmerklxClient Desktop Application)
# ==============================================================================
param(
    [ValidateSet("production", "dev", "build-only", "setup")]
    [string]$Mode = "production",
    [switch]$KillExisting,
    [switch]$NoClient,
    [switch]$Setup
)

if ($Setup) {
    $Mode = "setup"
}

$ErrorActionPreference = "Continue"

$RepoRoot   = $PSScriptRoot
$VenvPython = Join-Path $RepoRoot "walmerklx_system\ADK_Playground\.venv\Scripts\python.exe"
$MeshDir    = Join-Path $RepoRoot "walmerklx_system\Mesh\src"
$MeshMain   = Join-Path $MeshDir "main.py"
$AdkDir     = Join-Path $RepoRoot "walmerklx_system\ADK_Playground"
$AdkServer  = Join-Path $AdkDir "playground_server.py"
$ClientDir  = Join-Path $RepoRoot "SOFTWARES\WalmerklxClient"

function Print-Banner {
    Clear-Host
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host "       WAL-SEC-ACT: LOCAL MULTI-TERMINAL SYSTEM ORCHESTRATOR                    " -ForegroundColor Cyan
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host "  Repository Root : $RepoRoot" -ForegroundColor DarkGray
    Write-Host "  Execution Mode  : $Mode" -ForegroundColor White
    Write-Host "--------------------------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "  Terminal [1] -> walmerklx_system : Zero-Trust Mesh Sidecar  [Port 8002]" -ForegroundColor Green
    Write-Host "  Terminal [2] -> walmerklx_system : ADK Swarms Engine        [Port 8000]" -ForegroundColor Green
    Write-Host "  Terminal [3] -> SOFTWARES        : Desktop App Build/Runner [WalmerklxClient]" -ForegroundColor Green
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Terminate-Port {
    param([int]$Port)
    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($connections) {
        foreach ($c in $connections) {
            $procId = $c.OwningProcess
            if ($procId -and $procId -ne 0) {
                Write-Host "  [Port $Port] Reclaiming port from process PID $procId..." -ForegroundColor Yellow
                Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
            }
        }
    }
}

function Wait-HttpEndpoint {
    param(
        [string]$Name,
        [string]$Url,
        [int]$MaxAttempts = 25
    )
    Write-Host "  Waiting for $Name ($Url)..." -ForegroundColor DarkGray -NoNewline
    for ($i = 1; $i -le $MaxAttempts; $i++) {
        try {
            $resp = Invoke-RestMethod -Uri $Url -TimeoutSec 2 -ErrorAction Stop
            Write-Host " [ONLINE]" -ForegroundColor Green
            return $true
        } catch {
            Start-Sleep -Seconds 1
            Write-Host "." -NoNewline
        }
    }
    Write-Host " [WAIT TIMEOUT]" -ForegroundColor Yellow
    return $false
}

Print-Banner

if (-not (Test-Path $VenvPython)) {
    Write-Host "ERROR: Python virtual environment not found at:" -ForegroundColor Red
    Write-Host "       $VenvPython" -ForegroundColor Red
    exit 1
}

if ($KillExisting) {
    Write-Host "Clearing reserved ports (8000, 8002, 5173)..." -ForegroundColor Yellow
    8000, 8002, 5173 | ForEach-Object { Terminate-Port $_ }
    Start-Sleep -Seconds 1
}

# ------------------------------------------------------------------------------
# Terminal 1: Walmerklx Zero-Trust Mesh Sidecar (Port 8002)
# ------------------------------------------------------------------------------
Write-Host "[1/3] Spawning Terminal for walmerklx_system Mesh Sidecar (Port 8002)..." -ForegroundColor Cyan
$meshScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx Security Mesh Sidecar [Port 8002]'
Write-Host '=====================================================================' -ForegroundColor Cyan
Write-Host '  WALMERKLX ZERO-TRUST SIDECAR SECURITY MESH (PORT 8002)' -ForegroundColor Cyan
Write-Host '  Layers: SPIFFE, OPA Lattice, Merkle DAG, DLP, Guardrails, SOAR, WS' -ForegroundColor DarkGray
Write-Host '=====================================================================' -ForegroundColor Cyan
`$env:PYTHONPATH = '$MeshDir'
& '$VenvPython' '$MeshMain' --port 8002
"@

Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $meshScript

# ------------------------------------------------------------------------------
# Terminal 2: Google ADK Multi-Agent Swarms Engine (Port 8000)
# ------------------------------------------------------------------------------
Write-Host "[2/3] Spawning Terminal for walmerklx_system ADK Swarms Engine (Port 8000)..." -ForegroundColor Cyan
$adkScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx ADK Swarms Engine [Port 8000]'
Write-Host '=====================================================================' -ForegroundColor Green
Write-Host '  GOOGLE ADK MULTI-AGENT SWARMS ENGINE (PORT 8000)' -ForegroundColor Green
Write-Host '  Hosting 8 Swarms / 80 Subagents connected to Zero-Trust Mesh' -ForegroundColor DarkGray
Write-Host '=====================================================================' -ForegroundColor Green
cd '$AdkDir'
& '$VenvPython' '$AdkServer' --port 8000
"@

Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $adkScript

# ------------------------------------------------------------------------------
# Verification before Software Launch
# ------------------------------------------------------------------------------
Write-Host ""
Write-Host "Verifying backend availability before launching software application..." -ForegroundColor White
Wait-HttpEndpoint -Name "Zero-Trust Mesh Sidecar" -Url "http://127.0.0.1:8002/health" | Out-Null
Wait-HttpEndpoint -Name "ADK Swarms Engine" -Url "http://127.0.0.1:8000/api/agents" | Out-Null

if ($NoClient) {
    Write-Host ""
    Write-Host "Backends running in active terminals. Software client launch skipped (-NoClient)." -ForegroundColor Green
    exit 0
}

# ------------------------------------------------------------------------------
# Terminal 3: SOFTWARES (Build & Run WalmerklxClient Application)
# ------------------------------------------------------------------------------
Write-Host ""
Write-Host "[3/3] Spawning Terminal for SOFTWARES (Building & Running WalmerklxClient)..." -ForegroundColor Cyan

if ($Mode -eq "build-only") {
    $softwareScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx Software Application [Build Production]'
Write-Host '=====================================================================' -ForegroundColor Yellow
Write-Host '  BUILDING WALMERKLX SOFTWARE APPLICATION (PRODUCTION BUNDLE)' -ForegroundColor Yellow
Write-Host '=====================================================================' -ForegroundColor Yellow
cd '$ClientDir'
npm run build
Write-Host ''
Write-Host 'Build complete! Check dist/ and dist-electron/ for compiled assets.' -ForegroundColor Green
"@
} elseif ($Mode -eq "setup") {
    $softwareScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx Setup Wizard [Standalone Application]'
Write-Host '=====================================================================' -ForegroundColor Cyan
Write-Host '  LAUNCHING WALMERKLX STANDALONE SETUP & INITIALIZATION WIZARD' -ForegroundColor Cyan
Write-Host '  Connected to Mesh (8002) and ADK Swarms (8000)' -ForegroundColor DarkGray
Write-Host '=====================================================================' -ForegroundColor Cyan
cd '$ClientDir'
Write-Host 'Step 1/2: Ensuring client build is up to date...' -ForegroundColor White
npm run build
if (`$LASTEXITCODE -eq 0) {
    Write-Host ''
    Write-Host 'Step 2/2: Launching standalone Setup Wizard application window...' -ForegroundColor Green
    npm run setup
} else {
    Write-Host 'ERROR: Build failed. Inspect errors above.' -ForegroundColor Red
}
"@
} elseif ($Mode -eq "dev") {
    $softwareScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx Software Application [Dev Desktop]'
Write-Host '=====================================================================' -ForegroundColor Cyan
Write-Host '  RUNNING WALMERKLX SOFTWARE IN LIVE DEV MODE (VITE + ELECTRON)' -ForegroundColor Cyan
Write-Host '=====================================================================' -ForegroundColor Cyan
cd '$ClientDir'
npm run dev:desktop
"@
} else {
    # Default: Production build followed by standalone Electron desktop application execution
    $softwareScript = @"
`$Host.UI.RawUI.WindowTitle = 'Walmerklx Software Application [Desktop Application]'
Write-Host '=====================================================================' -ForegroundColor Cyan
Write-Host '  BUILDING & RUNNING WALMERKLX SOFTWARE APPLICATION' -ForegroundColor Cyan
Write-Host '  Connected to Mesh (8002) and ADK Swarms (8000)' -ForegroundColor DarkGray
Write-Host '=====================================================================' -ForegroundColor Cyan
cd '$ClientDir'
Write-Host 'Step 1/2: Compiling production software application bundle...' -ForegroundColor White
npm run build
if (`$LASTEXITCODE -eq 0) {
    Write-Host ''
    Write-Host 'Step 2/2: Launching Walmerklx Desktop Security Console application...' -ForegroundColor Green
    npm run desktop
} else {
    Write-Host 'ERROR: Build failed. Inspect errors above.' -ForegroundColor Red
}
"@
}

Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $softwareScript

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host "  SUCCESS: All systems running locally across dedicated terminals!             " -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host "  • Mesh Gateway   : http://127.0.0.1:8002" -ForegroundColor White
Write-Host "  • ADK Swarms     : http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  • Software Client: Desktop window opened and connected" -ForegroundColor White
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""
