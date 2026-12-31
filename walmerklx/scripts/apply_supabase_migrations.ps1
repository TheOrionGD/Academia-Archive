# ==============================================================================
# Walmerklx — Safe Supabase PostgreSQL Migration Runner (Non-Destructive)
#
# Usage:
#   $env:WALMERKLX_DATABASE_URL = "postgresql://...sslmode=verify-full"
#   .\scripts\apply_supabase_migrations.ps1
#   .\scripts\apply_supabase_migrations.ps1 -DryRun
#
# NEVER hardcode or commit Supabase credentials.
# ==============================================================================
param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$DbUrl = "$($env:WALMERKLX_DATABASE_URL)".Trim()

if ([string]::IsNullOrWhiteSpace($DbUrl)) {
    Write-Host "[ERROR] WALMERKLX_DATABASE_URL is not set. Supply your Supabase TLS PostgreSQL URI via environment." -ForegroundColor Red
    exit 1
}

if ($DbUrl -notmatch "^postgres(ql)?://") {
    Write-Host "[ERROR] WALMERKLX_DATABASE_URL must start with postgresql:// or postgres://." -ForegroundColor Red
    exit 1
}

if ($DbUrl -notmatch "sslmode=(require|verify-ca|verify-full)") {
    Write-Host "[ERROR] WALMERKLX_DATABASE_URL must enforce TLS (sslmode=verify-full recommended for Supabase)." -ForegroundColor Red
    exit 1
}

$Migrations = @(
    (Join-Path $RepoRoot "walmerklx_platform\data\migrations\001_initial_schema.sql"),
    (Join-Path $RepoRoot "walmerklx_platform\data\migrations\002_backup_dr_and_lifecycle.sql")
)

foreach ($m in $Migrations) {
    if (-not (Test-Path $m)) {
        Write-Host "[ERROR] Migration file missing: $m" -ForegroundColor Red
        exit 1
    }
    if ($DryRun) {
        Write-Host "[DRY-RUN] Would run: psql <WALMERKLX_DATABASE_URL> -v ON_ERROR_STOP=1 -f $m" -ForegroundColor Cyan
    } else {
        $psql = Get-Command psql -ErrorAction SilentlyContinue
        if (-not $psql) {
            Write-Host "[ERROR] psql CLI not found in PATH. Install PostgreSQL client tools or run migrations in Supabase SQL Editor." -ForegroundColor Red
            exit 1
        }
        Write-Host "[MIGRATE] Applying $m ..." -ForegroundColor Green
        & $psql.Source "$DbUrl" -v ON_ERROR_STOP=1 -f "$m"
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERROR] Migration failed: $m" -ForegroundColor Red
            exit $LASTEXITCODE
        }
    }
}

Write-Host "[OK] Migration step complete." -ForegroundColor Green
