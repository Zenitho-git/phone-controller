# -*- coding: utf-8 -*-
"""
Console launcher - Windows friendly
Double-click launch_console.bat or run from CMD
"""

import os
import sys

# Windows UTF-8 fix
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

    # Enable ANSI colors on Windows 10+
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except:
        pass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# Check Kivy (needed for protocol imports)
try:
    import kivy  # noqa
except ImportError:
    print("[WARN] Kivy not installed. Installing...")
    print("Run install_deps.bat for a smoother experience.")
    print()

# Launch console
try:
    from pc_client.console_main import main
    if __name__ == "__main__":
        main()
except Exception as e:
    print(f"Error: {e}")
    print("\nRun install_deps.bat to install dependencies!")
    input("Press Enter to exit...")
