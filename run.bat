@echo off
setlocal
title NADRA Citizen Management System
cd /d "%~dp0"

echo ============================================================
echo   NADRA Citizen Management System
echo   University Data Structures Project
echo ============================================================
echo.

rem --- Check that Python is available -------------------------------
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found on this computer.
    echo Please install Python 3.10 or newer from https://www.python.org
    echo and tick "Add Python to PATH" during installation.
    echo Then double-click run.bat again.
    pause
    exit /b 1
)

rem --- First-time setup: create venv if missing ---------------------
if not exist "venv\Scripts\python.exe" (
    echo First-time setup: creating virtual environment ^(venv^)...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Could not create the virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created successfully.
) else (
    echo [OK] Virtual environment found.
)

rem --- First-time setup: install requirements if needed -------------
if not exist "venv\.setup_complete" (
    echo First-time setup: installing requirements...
    "venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Could not install requirements.
        pause
        exit /b 1
    )
    echo setup complete> "venv\.setup_complete"
    echo [OK] Requirements installed successfully.
) else (
    echo [OK] Requirements already installed. Skipping setup.
)

rem --- Start the application -----------------------------------------
echo.
echo Application is starting...
echo Your link is ready: http://localhost:8000
echo Open the link above in your browser to use the application.
echo Press Ctrl+C in this window to stop the application.
echo.

set PORT=8000
"venv\Scripts\python.exe" backend\server.py

echo.
echo Application stopped. Thank you for using the system.
pause
endlocal
