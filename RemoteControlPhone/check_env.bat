@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title EnvCheck
color 0F

echo.
echo  [CHECK] Environment Check Tool
echo  ================================================
echo.

cd /d "%~dp0"

echo  --- Python Check ---
python --version 2>&1
if errorlevel 1 (
    echo  [FAIL] Python NOT found!
    echo.
    echo  Install Python 3.10+ from https://www.python.org/downloads/
    echo  IMPORTANT: Check "Add Python to PATH" during install!
    echo.
    pause
    exit /b 1
) else (
    echo  [OK] Python is installed
)
echo.

echo  --- Dependencies Check ---
python -c "import kivy; print('[OK] Kivy ' + kivy.__version__)" 2>&1
if errorlevel 1 (
    echo  [MISSING] Kivy not installed
    echo  Fix: pip install kivy
    set KIVY_MISSING=1
) else (
    set KIVY_OK=1
)

python -c "import colorama; print('[OK] Colorama installed')" 2>&1
if errorlevel 1 (
    echo  [MISSING] Colorama not installed
    echo  Fix: pip install colorama
    set COLORAMA_MISSING=1
)

python -c "import pyinstaller; print('[OK] PyInstaller ' + pyinstaller.__version__)" 2>&1
if errorlevel 1 (
    echo  [INFO] PyInstaller not installed ^(only for packaging exe^)
    echo          Install: pip install pyinstaller
) else (
    echo  [OK] PyInstaller is installed
)
echo.

echo  --- Project Files Check ---
if exist "run_find_phone.py" (
    echo  [OK] run_find_phone.py
) else (
    echo  [FAIL] run_find_phone.py MISSING!
)

if exist "pc_client\client.py" (
    echo  [OK] pc_client\client.py
) else (
    echo  [FAIL] pc_client\client.py MISSING!
)

if exist "common\protocol.py" (
    echo  [OK] common\protocol.py
) else (
    echo  [FAIL] common\protocol.py MISSING!
)

if exist "android_app\service.py" (
    echo  [OK] android_app\service.py
) else (
    echo  [FAIL] android_app\service.py MISSING!
)
echo.

echo  --- Network Check ---
echo  PC and phone must be on the SAME WiFi.
echo  Port 9527 needs to be allowed through firewall.
echo.

echo  ================================================
echo   Next Steps:
echo.

if defined KIVY_MISSING (
    echo   1. Install deps: pip install kivy colorama
    echo      ^(or run: python -m pip install kivy colorama^)
    echo   2. Double-click "launch_ring.bat" to start
) else (
    echo   1. Double-click "launch_ring.bat" to start
)
echo   2. Phone APK needs separate building ^(see README^)
echo  ================================================
echo.

pause
