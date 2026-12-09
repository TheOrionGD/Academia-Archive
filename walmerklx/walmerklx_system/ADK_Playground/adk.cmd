@echo off
"%~dp0.venv\Scripts\python.exe" -c "from google.adk.cli import main; main()" %*
