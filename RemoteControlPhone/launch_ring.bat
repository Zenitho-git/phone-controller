@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title Phone Ring Controller
color 0A

echo.
echo  ========================================
echo    Phone Remote Ring - Starting...
echo  ========================================
echo.

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python NOT found!
    echo.
    echo Install Python 3.10+ from https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during install!
    echo.
    pause
    exit /b 1
)

REM Install Kivy if missing
python -c "import kivy" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Kivy missing. Installing now...
    echo This may take 2-5 minutes. Please wait...
    echo.
    python -m pip install kivy
    if errorlevel 1 (
        echo.
        echo [ERROR] Kivy installation FAILED!
        echo.
        echo Troubleshooting:
        echo   1. Check internet connection
        echo   2. Try: python -m pip install --upgrade pip
        echo   3. Try: python -m pip install kivy -i https://pypi.tuna.tsinghua.edu.cn/simple
        echo   4. If all fails, use PyCharm Terminal to install
        echo.
        pause
        exit /b 1
    )
    echo.
    echo [OK] Kivy installed successfully!
)

REM Install colorama if missing
python -c "import colorama" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Installing colorama...
    python -m pip install colorama >nul 2>&1
)

echo.
echo [START] Launching ring controller...
echo.

python run_find_phone.py

echo.
echo [EXIT] Program ended.
pause
