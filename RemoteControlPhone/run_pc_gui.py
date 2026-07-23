# -*- coding: utf-8 -*-
"""
PC GUI launcher - Windows friendly
Double-click run_pc_gui.py or launch_gui.bat
"""

import os
import sys

# Windows UTF-8 fix
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

# Check Kivy
try:
    import kivy  # noqa
except ImportError:
    print("Kivy not installed. Falling back to console mode...")
    print("To install: double-click install_deps.bat")
    print()
    # Launch console mode instead
    try:
        from pc_client.console_main import main
        main()
    except Exception as e:
        print(f"Error: {e}")
        print("Run install_deps.bat first!")
        input("Press Enter...")
    sys.exit(0)

# Launch GUI
try:
    from pc_client.main import RemoteControlApp
    if __name__ == "__main__":
        RemoteControlApp().run()
except Exception as e:
    print(f"GUI failed: {e}")
    print("Trying console mode...")
    try:
        from pc_client.console_main import main
        main()
    except Exception as e2:
        print(f"Console also failed: {e2}")
        print("\nRun install_deps.bat to install dependencies!")
        input("Press Enter to exit...")
