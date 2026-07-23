@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title Phone Console Controller
color 0E

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python NOT found!
    echo Install: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Install Kivy if missing
python -c "import kivy" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Installing Kivy...
    python -m pip install kivy
    if errorlevel 1 (
        echo [ERROR] Install failed!
        echo Try: pip install kivy
        pause
        exit /b 1
    )
    echo [OK] Done!
)

REM Install colorama if missing
python -c "import colorama" >nul 2>&1
if errorlevel 1 (
    python -m pip install colorama >nul 2>&1
)

echo.
echo ========================================
echo   Console Mode - Ready
echo ========================================
echo.

python pc_client/run_console.py

echo.
echo [EXIT] Program ended.
pause
