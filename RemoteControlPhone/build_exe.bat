@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title Build EXE
color 0C

echo.
echo  ================================================
echo    Build EXE - Phone Controller
echo  ================================================
echo.

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python NOT found!
    echo Install Python 3.10+: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Install PyInstaller if missing
python -c "import pyinstaller" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Installing PyInstaller...
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] PyInstaller install failed!
        echo Try: pip install pyinstaller
        pause
        exit /b 1
    )
)

REM Install Kivy if missing (needed for build)
python -c "import kivy" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Installing Kivy ^(needed for build^)...
    python -m pip install kivy
    if errorlevel 1 (
        echo [ERROR] Kivy install failed!
        pause
        exit /b 1
    )
)

echo.
echo Select build target:
echo   1^) Quick Ring ^(FindMyPhone.exe^) - SIMPLEST
echo   2^) GUI Control Panel ^(PhoneController.exe^)
echo   3^) Console Version ^(PhoneRinger.exe^)
echo   4^) Build ALL ^(recommended^)
echo   5^) Environment check only
echo.
set /p CHOICE="Choice [4]: "

if "%CHOICE%"=="" set CHOICE=4

if "%CHOICE%"=="1" goto :build_quick
if "%CHOICE%"=="2" goto :build_gui
if "%CHOICE%"=="3" goto :build_console
if "%CHOICE%"=="4" goto :build_all
if "%CHOICE%"=="5" goto :check_only

echo Invalid choice.
pause
exit /b 1

:build_quick
echo.
echo [BUILD] Building FindMyPhone.exe...
cd /d "%~dp0"
python -m PyInstaller --name=FindMyPhone --onefile --noconfirm --paths=. quick_start.py
if errorlevel 1 goto :build_fail
echo [OK] FindMyPhone.exe built!
goto :done

:build_gui
echo.
echo [BUILD] Building PhoneController.exe...
cd /d "%~dp0pc_client"
python -m PyInstaller --name=PhoneController --windowed --onefile --noconfirm --paths=.. main.py
if errorlevel 1 goto :build_fail
echo [OK] PhoneController.exe built!
goto :done

:build_console
echo.
echo [BUILD] Building PhoneRinger.exe...
cd /d "%~dp0pc_client"
python -m PyInstaller --name=PhoneRinger --onefile --noconfirm --paths=.. console_main.py
if errorlevel 1 goto :build_fail
echo [OK] PhoneRinger.exe built!
goto :done

:build_all
echo.
echo === Building all 3 versions ===
echo.

cd /d "%~dp0"
echo [1/3] Building FindMyPhone.exe...
python -m PyInstaller --name=FindMyPhone --onefile --noconfirm --paths=. quick_start.py
if errorlevel 1 goto :build_fail

echo.
echo [2/3] Building PhoneController.exe...
cd /d "%~dp0pc_client"
python -m PyInstaller --name=PhoneController --windowed --onefile --noconfirm --paths=.. main.py
if errorlevel 1 goto :build_fail

echo.
echo [3/3] Building PhoneRinger.exe...
python -m PyInstaller --name=PhoneRinger --onefile --noconfirm --paths=.. console_main.py
if errorlevel 1 goto :build_fail

echo.
echo ================================================
echo   ALL BUILDS COMPLETE!
echo ================================================
echo.
echo Collecting EXE files...
if not exist "%~dp0dist_exe" mkdir "%~dp0dist_exe"

if exist "%~dp0dist\FindMyPhone.exe" copy /y "%~dp0dist\FindMyPhone.exe" "%~dp0dist_exe\" >nul
if exist "%~dp0pc_client\dist\PhoneController.exe" copy /y "%~dp0pc_client\dist\PhoneController.exe" "%~dp0dist_exe\" >nul
if exist "%~dp0pc_client\dist\PhoneRinger.exe" copy /y "%~dp0pc_client\dist\PhoneRinger.exe" "%~dp0dist_exe\" >nul

echo.
echo Files in dist_exe:
dir /b "%~dp0dist_exe\*.exe" 2>nul
echo.
goto :done

:check_only
echo.
echo [CHECK] Running environment check...
python -c "import kivy; print('Kivy OK:', kivy.__version__)" 2>&1
python -c "import pyinstaller; print('PyInstaller OK:', pyinstaller.__version__)" 2>&1
goto :done

:build_fail
echo.
echo [ERROR] Build FAILED!
echo Check error messages above.
echo.

:done
echo.
echo Press any key to exit...
pause >nul
