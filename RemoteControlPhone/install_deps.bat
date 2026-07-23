@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title Install Dependencies
color 0D

echo.
echo  ================================================
echo    Install Dependencies - Phone Controller
echo  ================================================
echo.

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python NOT found!
    echo.
    echo Please install Python 3.10+ first:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Check "Add Python to PATH" during install!
    echo.
    pause
    exit /b 1
)

echo [OK] Python detected:
python --version
echo.

echo This will install: kivy, colorama, pyinstaller
echo Total download: ~100-150MB
echo Time: 2-5 minutes
echo.

set /p CONFIRM="Proceed? [Y/n]: "
if /i "%CONFIRM%"=="n" (
    echo Cancelled.
    pause
    exit /b 0
)

echo.
echo [1/4] Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [2/4] Installing Kivy ^(the big one, 2-5 min^)...
echo Please wait, this is normal...
echo.
python -m pip install kivy
if errorlevel 1 (
    echo.
    echo [WARN] Failed. Trying China mirror...
    python -m pip install kivy -i https://pypi.tuna.tsinghua.edu.cn/simple
)
echo.

echo [3/4] Installing colorama...
python -m pip install colorama
echo.

echo [4/4] Installing PyInstaller ^(optional^)...
python -m pip install pyinstaller
echo.

echo ================================================
echo  Verifying...
echo ================================================
echo.

python -c "import kivy; print('[OK] Kivy', kivy.__version__)" 2>&1
if errorlevel 1 (
    echo [FAIL] Kivy still not working!
    echo.
    echo Try manual install in PyCharm Terminal:
    echo   pip install kivy
    echo   pip install colorama
    goto :end
)

python -c "import colorama; print('[OK] Colorama OK')" 2>&1
python -c "import pyinstaller; print('[OK] PyInstaller OK')" 2>&1

echo.
echo ================================================
echo   ALL DEPENDENCIES INSTALLED!
echo ================================================
echo.
echo Next steps:
echo   - Double-click launch_ring.bat to ring phone
echo   - Double-click launch_gui.bat for control panel
echo   - Run build_exe.bat to package as .exe
echo.

:end
pause
