@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title Phone Control Panel
color 0B

echo.
echo  ========================================
echo    Phone Control Panel - Starting...
echo  ========================================
echo.

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python NOT found!
    echo Install Python 3.10+ from https://www.python.org/downloads/
    echo Check "Add to PATH" during install!
    pause
    exit /b 1
)

REM Install Kivy if missing
python -c "import kivy" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Kivy missing. Installing...
    echo This takes 2-5 minutes...
    echo.
    python -m pip install kivy
    if errorlevel 1 (
        echo [ERROR] Install failed!
        echo Try in PyCharm Terminal: pip install kivy
        pause
        exit /b 1
    )
    echo [OK] Kivy installed!
)

REM Install colorama if missing
python -c "import colorama" >nul 2>&1
if errorlevel 1 (
    python -m pip install colorama >nul 2>&1
)

echo [START] Opening control panel...
echo.

python run_pc_gui.py

echo.
echo [EXIT] Program ended.
pause
