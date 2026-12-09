# ADK Multi-Agent Playground PowerShell Control Panel
$ErrorActionPreference = "Continue"

$ColorSuccess = "Green"
$ColorWarning = "Yellow"
$ColorError = "Red"
$ColorInfo = "Cyan"

$scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { $PWD }
$venv = Join-Path $scriptDir ".venv\Scripts"
if (!(Test-Path $venv)) {
    $venv = Join-Path $PWD ".venv\Scripts"
}

function Write-StyledHeader {
    param([string]$Title)
    Write-Host "=====================================================================" -ForegroundColor $ColorInfo
    Write-Host "  $Title" -ForegroundColor $ColorInfo
    Write-Host "=====================================================================" -ForegroundColor $ColorInfo
    Write-Host ""
}

function Kill-Port {
    param([int]$Port)
    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($connections) {
        foreach ($conn in $connections) {
            $pidToKill = $conn.OwningProcess
            if ($pidToKill -and $pidToKill -ne 0) {
                Write-Host "  [i] Found process $pidToKill on port $Port" -ForegroundColor $ColorWarning
                Stop-Process -Id $pidToKill -Force -ErrorAction SilentlyContinue
                Write-Host "  [OK] Terminated PID $pidToKill on port $Port" -ForegroundColor $ColorSuccess
            }
        }
    }
}

while ($true) {
    Clear-Host
    Write-StyledHeader "GOOGLE ADK (AGENT DEVELOPMENT KIT) PLAYGROUND PANEL"
    Write-Host "Available Agent Swarms:" -ForegroundColor White
    Write-Host "  • [1] All Swarms Combined   (8 Swarms, 80 Subagents) -> Port 8000" -ForegroundColor $ColorInfo
    Write-Host "  • [2] Finance Swarm Agent   (10 Subagents: Analyzer, Fraud, Credit, Portfolio, Risk, etc.) -> Port 8001" -ForegroundColor $ColorSuccess
    Write-Host "  • [3] Medical Swarm Agent   (10 Subagents: Triage, EHR, Diagnosis, Lab, Rx, etc.) -> Port 8004" -ForegroundColor $ColorWarning
    Write-Host "  • [4] Trifecta Swarm Agent  (10 Subagents: Parser, Checkpoint, Quiz, Coach, Plan, etc.) -> Port 8003" -ForegroundColor $ColorInfo
    Write-Host ""
    Write-Host "Unified Engine, Mesh & Client:" -ForegroundColor Gray
    Write-Host "  • [5] Custom Interactive Multi-Agent Web Playground -> Port 8000" -ForegroundColor White
    Write-Host "  • [6] Launch Walmerklx Zero-Trust Security Mesh Sidecar -> Port 8002" -ForegroundColor $ColorSuccess
    Write-Host "  • [7] Launch Walmerklx Desktop Security Console (Electron UI)" -ForegroundColor $ColorInfo
    Write-Host "  • [8] Launch FULL ECOSYSTEM (Mesh 8002 + ADK Swarms 8000 + Desktop UI)" -ForegroundColor $ColorTitle
    Write-Host "  • [9] Run Automated Tests for all 8 Swarms (80 Subagents)" -ForegroundColor $ColorInfo
    Write-Host "  • [10] Terminate All Active Ports (8000, 8001, 8002, 8003, 8004, 5173, 8080)" -ForegroundColor $ColorError
    Write-Host "  • [11] Exit" -ForegroundColor Gray
    Write-Host ""

    $choice = Read-Host "Select option (1-11)"
    Write-Host ""

    switch ($choice) {
        "1" {
            Write-Host "Starting Official Google ADK Web UI for ALL agents on http://localhost:8000 ..." -ForegroundColor $ColorSuccess
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$scriptDir'; & '$venv\python.exe' -c `"from google.adk.cli import main; main()`" web agents --port 8000`""
            Start-Sleep -Seconds 2
            Start-Process "http://localhost:8000"
        }
        "2" {
            Write-Host "Starting Official Google ADK Web UI for FINANCE AGENT on http://localhost:8001 ..." -ForegroundColor $ColorSuccess
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$scriptDir'; & '$venv\python.exe' -c `"from google.adk.cli import main; main()`" web agents/finance_agent --port 8001`""
            Start-Sleep -Seconds 2
            Start-Process "http://localhost:8001"
        }
        "3" {
            Write-Host "Starting Official Google ADK Web UI for MEDICAL AGENT on http://localhost:8004 ..." -ForegroundColor $ColorSuccess
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$scriptDir'; & '$venv\python.exe' -c `"from google.adk.cli import main; main()`" web agents/medical_agent --port 8004`""
            Start-Sleep -Seconds 2
            Start-Process "http://localhost:8004"
        }
        "4" {
            Write-Host "Starting Official Google ADK Web UI for TRIFECTA AGENT on http://localhost:8003 ..." -ForegroundColor $ColorSuccess
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$scriptDir'; & '$venv\python.exe' -c `"from google.adk.cli import main; main()`" web agents/trifecta_agent --port 8003`""
            Start-Sleep -Seconds 2
            Start-Process "http://localhost:8003"
        }
        "5" {
            Write-Host "Starting Custom Interactive Multi-Agent Playground on http://localhost:8000 ..." -ForegroundColor $ColorSuccess
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$scriptDir'; & '$venv\python.exe' playground_server.py --port 8000`""
            Start-Sleep -Seconds 2
            Start-Process "http://localhost:8000"
        }
        "6" {
            Write-Host "Starting Walmerklx Zero-Trust Security Mesh on http://127.0.0.1:8002 ..." -ForegroundColor $ColorSuccess
            $meshSrc = Join-Path $scriptDir "..\Mesh\src"
            $meshMain = Join-Path $meshSrc "main.py"
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$meshSrc'; `$env:PYTHONPATH='$meshSrc'; & '$venv\python.exe' '$meshMain' --port 8002`""
            Start-Sleep -Seconds 2
            Start-Process "http://127.0.0.1:8002/health"
        }
        "7" {
            Write-Host "Starting Walmerklx Desktop Security Console..." -ForegroundColor $ColorSuccess
            $clientDir = Join-Path $scriptDir "..\..\SOFTWARES\WalmerklxClient"
            Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$clientDir'; npm run dev:desktop`""
        }
        "8" {
            Write-Host "Launching Full Walmerklx Interconnected Ecosystem..." -ForegroundColor $ColorSuccess
            $rootPs1 = Join-Path $scriptDir "..\..\start_ecosystem.ps1"
            Start-Process powershell -ArgumentList "-NoExit -File `"$rootPs1`""
        }
        "9" {
            Write-Host "Running pytest for all 8 swarms (80 subagents)..." -ForegroundColor $ColorInfo
            & "$venv\python.exe" -m pytest tests/test_all_agents.py -v
            Write-Host ""
            Read-Host "Press Enter to return to menu..."
        }
        "10" {
            Write-Host "Terminating Ports 8000, 8001, 8002, 8003, 8004, 5173, 8080..." -ForegroundColor $ColorWarning
            8000, 8001, 8002, 8003, 8004, 5173, 8080 | ForEach-Object { Kill-Port $_ }
            Start-Sleep -Seconds 1
            Write-Host "All ports cleared." -ForegroundColor $ColorSuccess
            Start-Sleep -Seconds 1
        }
        "11" {
            Write-Host "Goodbye!" -ForegroundColor $ColorSuccess
            exit
        }
    }
}
