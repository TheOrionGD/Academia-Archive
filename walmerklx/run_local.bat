@echo off
REM ==============================================================================
REM Walmerklx Local Multi-Terminal Launcher
REM Opens dedicated terminals for walmerklx_system and builds/runs SOFTWARES
REM ==============================================================================
powershell -ExecutionPolicy Bypass -File "%~dp0run_local.ps1" %*
