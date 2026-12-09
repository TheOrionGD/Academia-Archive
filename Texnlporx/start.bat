@echo off
:: Texnlporx NLP System Startup Script for Windows
title Texnlporx NLP System
cls
echo ==================================================
echo           TEXNLPORX NLP SYSTEM (PYTHON)
echo ==================================================
echo.

:: Verify Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not present in your system PATH.
    echo Please install Python 3.12+ and try again.
    echo.
    pause
    exit /b 1
)

:: Verify and install dependencies if missing
echo [INFO] Verifying package dependencies...
python -c "import nltk, textblob, langdetect, numpy, scipy, sklearn, pypdf" >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Some package dependencies are missing. Installing from requirements.txt...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Dependency installation failed. Please run "pip install -r requirements.txt" manually.
        echo.
        pause
        exit /b 1
    )
    echo [INFO] Dependencies installed successfully.
) else (
    echo [INFO] All package dependencies verified.
)

:menu
echo.
echo ==================================================
echo  Main Menu
echo ==================================================
echo  [1] Run Interactive CLI Analyzer (main.py)
echo  [2] Run Advanced Feature Demo (example.py)
echo  [3] Run Automated Test Suite (pytest)
echo  [4] Exit
echo ==================================================
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    cls
    echo Starting Interactive CLI Analyzer...
    echo.
    python main.py
    echo.
    echo Press any key to return to the menu...
    pause >nul
    cls
    goto menu
)
if "%choice%"=="2" (
    cls
    echo Starting Advanced Feature Demo...
    echo.
    python example.py
    echo.
    echo Press any key to return to the menu...
    pause >nul
    cls
    goto menu
)
if "%choice%"=="3" (
    cls
    echo Starting Automated Test Suite...
    echo.
    python -m pytest tests/
    echo.
    echo Press any key to return to the menu...
    pause >nul
    cls
    goto menu
)
if "%choice%"=="4" (
    echo Goodbye!
    exit /b 0
)

echo [ERROR] Invalid choice. Please enter a number between 1 and 4.
goto menu
