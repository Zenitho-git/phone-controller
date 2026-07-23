# -*- coding: utf-8 -*-
"""
Windows First-Time Setup Wizard
Run this if double-clicking .bat files doesn't work.
This script is pure Python - no Kivy needed!

Usage:
  python setup_windows.py
  or double-click (if Python is associated with .py files)
"""

import os
import sys
import subprocess
import time

if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)

BANNER = r"""
  ____  _           _    ____                       _     _   
 |  _ \| |__  _   _| |__/ ___|  ___ ___  _ __   ___| |__ (_)  
 | |_) | '_ \| | | | '_ \___ \ / __/ _ \| '_ \ / __| '_ \| | 
 |  __/| | | | |_| | |_) |__) | (_| (_) | | | | (__| | | | |  
 |_|   |_| |_|\__,_|_.__/____/ \___\___/|_| |_|\___|_| |_|_|  
                                                                
   Phone Remote Ring - Windows Setup
"""

def section(title):
    print()
    print("=" * 55)
    print(f"  {title}")
    print("=" * 55)

def run_cmd(cmd, show_output=True):
    """Run a command and return (returncode, output)"""
    try:
        if show_output:
            result = subprocess.run(cmd, shell=True, capture_output=False)
        else:
            result = subprocess.run(cmd, shell=True, capture_output=True)
        return result.returncode
    except Exception as e:
        print(f"  Error running: {cmd}")
        print(f"  {e}")
        return 1

def check_python():
    section("Step 1: Checking Python")
    try:
        result = subprocess.run("python --version", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  [OK] {result.stdout.strip()}")
            return True
        else:
            print("  [FAIL] Python not found in PATH")
            return False
    except:
        print("  [FAIL] Cannot run python")
        return False

def check_pip():
    section("Step 2: Checking pip")
    result = subprocess.run("python -m pip --version", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  [OK] pip is available")
        return True
    else:
        print("  [FAIL] pip not available")
        return False

def install_dependencies():
    section("Step 3: Installing Dependencies")
    print("  This will install:")
    print("    - kivy       (GUI framework, ~80MB)")
    print("    - colorama   (console colors)")
    print("    - pyinstaller (optional, for .exe packaging)")
    print()
    print("  Total download: ~100-150MB")
    print("  Time: 2-5 minutes depending on speed")
    print()

    confirm = input("  Proceed with installation? [Y/n]: ").strip().lower()
    if confirm == "n":
        print("  Skipped. You can run install_deps.bat later.")
        return False

    # Upgrade pip first
    print("\n  [1/4] Upgrading pip...")
    run_cmd("python -m pip install --upgrade pip", show_output=False)

    # Install Kivy
    print("  [2/4] Installing Kivy (this is the big one)...")
    print("        Please wait...")
    code = run_cmd("python -m pip install kivy", show_output=True)
    if code != 0:
        print("  [WARN] Primary install failed. Trying mirror...")
        code = run_cmd(
            "python -m pip install kivy -i https://pypi.tuna.tsinghua.edu.cn/simple",
            show_output=True
        )
    if code != 0:
        print("\n  [FAIL] Kivy installation failed!")
        print("  Please try manual install in PyCharm Terminal:")
        print("    pip install kivy")
        return False
    print("  [OK] Kivy installed!")

    # Install colorama
    print("\n  [3/4] Installing colorama...")
    run_cmd("python -m pip install colorama", show_output=False)
    print("  [OK] Colorama installed!")

    # Install pyinstaller (optional)
    print("\n  [4/4] Installing PyInstaller (optional)...")
    code = run_cmd("python -m pip install pyinstaller", show_output=False)
    if code == 0:
        print("  [OK] PyInstaller installed!")
    else:
        print("  [INFO] PyInstaller skipped (not critical)")

    return True

def verify_install():
    section("Step 4: Verifying Installation")
    all_ok = True

    result = subprocess.run(
        "python -c \"import kivy; print(kivy.__version__)\"",
        shell=True, capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"  [OK] Kivy {result.stdout.strip()}")
    else:
        print("  [FAIL] Kivy not working")
        all_ok = False

    result = subprocess.run(
        "python -c \"import colorama\"",
        shell=True, capture_output=True, text=True
    )
    if result.returncode == 0:
        print("  [OK] Colorama ready")
    else:
        print("  [WARN] Colorama not installed (non-critical)")

    # Check project files
    files_to_check = [
        "run_find_phone.py",
        "common/protocol.py",
        "pc_client/client.py",
    ]
    for f in files_to_check:
        if os.path.exists(f):
            print(f"  [OK] {f}")
        else:
            print(f"  [FAIL] {f} MISSING!")
            all_ok = False

    return all_ok

def show_next_steps():
    section("Setup Complete!")
    print()
    print("  You can now run these:")
    print()
    print("  [1] Double-click: launch_ring.bat")
    print("      -> One-click ring (simplest!)")
    print()
    print("  [2] Double-click: launch_gui.bat")
    print("      -> GUI control panel")
    print()
    print("  [3] Double-click: launch_console.bat")
    print("      -> Command-line console")
    print()
    print("  [4] In PyCharm: right-click run_find_phone.py -> Run")
    print()
    print("  For packaging as .exe: double-click build_exe.bat")
    print()
    print("  For phone APK: see GITHUB_ACTIONS_README.md")
    print()

def main():
    print(BANNER)

    # Step 1: Python
    if not check_python():
        print("\n  [ERROR] Python 3.10+ is required!")
        print("  Download: https://www.python.org/downloads/")
        print("  Remember to check 'Add to PATH' during install!")
        input("\n  Press Enter to exit...")
        return

    # Step 2: pip
    if not check_pip():
        print("\n  [ERROR] pip is not available!")
        print("  Try: python -m ensurepip --upgrade")
        input("\n  Press Enter to exit...")
        return

    # Step 3: Install deps
    installed = install_dependencies()

    # Step 4: Verify
    ok = verify_install()

    if ok:
        show_next_steps()
    else:
        print("\n  [WARN] Some issues detected.")
        print("  Try running install_deps.bat")
        print("  Or in PyCharm Terminal: pip install kivy colorama")

    input("\n  Press Enter to exit...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(0)
