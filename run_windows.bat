@echo off
title HealthTrack - Vitality & Performance OS Launcher
echo ======================================================================
echo                 [HealthTrack Showcase Launcher - Windows]
echo ======================================================================
echo.

:: Check for python installation
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python was not found in your system PATH.
    echo Please install Python 3.10+ from https://www.python.org/ and check
    echo 'Add Python to PATH' during installation.
    pause
    exit /b 1
)

:: Create virtual environment if missing
if not exist ".venv" (
    echo [1/3] Creating isolated Python virtual environment (.venv)...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

:: Activate virtual environment
call .venv\Scripts\activate.bat

:: Install / verify dependencies
echo [2/3] Checking and installing project requirements...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
if %errorlevel% neq 0 (
    echo [WARNING] Dependency installation encountered warnings, proceeding...
)

:: Launch master runner
echo [3/3] Booting HealthTrack (FastAPI + Streamlit)...
echo.
python run.py

pause
