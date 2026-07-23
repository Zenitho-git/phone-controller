# -*- coding: utf-8 -*-
"""
One-click ring launcher - Windows friendly
Double-click run_find_phone.py or launch_ring.bat

This is a PURE CONSOLE script - no Kivy needed for basic ring!
If Kivy is available, it will use the fancy GUI.
If not, it falls back to console mode automatically.
"""

import os
import sys
import subprocess

# Windows UTF-8 fix
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

# Check if Kivy is available
try:
    import kivy  # noqa
    KIVY_AVAILABLE = True
except ImportError:
    KIVY_AVAILABLE = False

# Check if GUI version exists
GUI_AVAILABLE = os.path.exists(os.path.join(PROJECT_ROOT, "pc_client", "main.py"))

def try_gui_first():
    """Try to launch GUI version if available"""
    if not KIVY_AVAILABLE:
        return False
    try:
        # Try running the GUI
        from pc_client.main import RemoteControlApp
        print("[INFO] Launching GUI control panel...")
        RemoteControlApp().run()
        return True
    except Exception as e:
        print(f"[WARN] GUI failed: {e}")
        print("[INFO] Falling back to console mode...")
        return False

def console_ring():
    """Console-based ring mode - no Kivy needed!"""
    import socket
    import json
    import time
    import threading

    # Import our protocol
    try:
        from common.protocol import (
            create_message, CMD_RING, CMD_STOP_RING,
            CMD_STATUS, CMD_PING, DEFAULT_PORT
        )
        from pc_client.client import PhoneClient, NetworkScanner
    except ImportError as e:
        print(f"[ERROR] Missing module: {e}")
        print("\nMake sure all project files are present!")
        input("\nPress Enter to exit...")
        return

    BANNER = r"""
========================================================
       PHONE RING CONTROLLER  v1.0.0
========================================================
  Scan network -> Find phone -> Make it ring!
  (PC and phone must be on same WiFi)
========================================================
"""
    MENU = r"""
  [1] Quick Ring (scan + ring)
  [2] Enter IP manually
  [3] Ping phone
  [4] Stop ring
  [5] Exit
"""

    print(BANNER)

    # Scan network
    print("[SCAN] Looking for phone...")
    scanner = NetworkScanner()
    found = scanner.scan_fast(timeout=1.5)

    # Select phone
    ip = None
    if found:
        if len(found) == 1:
            ip = found[0]
            print(f"\n[OK] Using found phone: {ip}")
        else:
            print(f"\nFound {len(found)} devices:")
            for i, fip in enumerate(found, 1):
                print(f"  [{i}] {fip}")
            choice = input(f"Select [1-{len(found)}] or enter IP: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(found):
                ip = found[int(choice) - 1]
            elif choice:
                ip = choice

    if not ip:
        ip = input("\nEnter phone IP manually: ").strip()
        if not ip:
            print("No IP provided. Exiting.")
            return

    print(f"\n[READY] Target: {ip}")

    # Main loop
    while True:
        print(MENU)
        choice = input("Choice [1]: ").strip() or "1"

        if choice == "1":
            # Ring
            print(f"\n[RING] Connecting to {ip}:{DEFAULT_PORT}...")
            client = PhoneClient(ip, DEFAULT_PORT, timeout=8)
            if not client.connect():
                print(f"[FAIL] Cannot connect to {ip}")
                print("Check: 1) Same WiFi 2) APK running 3) Firewall")
                continue

            print(f"[OK] Connected!")
            print("[RING] Sending MAX VOLUME ring command...")
            resp = client.ring(volume="max")

            if resp and resp.get("status") == "OK":
                print("\n" + "="*55)
                print("  >>> PHONE IS RINGING AT MAX VOLUME! <<<")
                print("  >>> GO FIND IT!                    <<<")
                print("="*55)
                print("\nPress Enter to STOP ringing...")
                input()
                client.stop_ring()
                print("[OK] Ringing stopped.")
            else:
                msg = resp.get("message", "No response") if resp else "Connection lost"
                print(f"[FAIL] {msg}")

            client.disconnect()

        elif choice == "2":
            new_ip = input("Enter phone IP: ").strip()
            if new_ip:
                ip = new_ip
                print(f"[OK] Target: {ip}")

        elif choice == "3":
            client = PhoneClient(ip, DEFAULT_PORT, timeout=5)
            if client.connect():
                resp = client.ping()
                if resp and resp.get("status") == "OK":
                    lat = resp.get("latency_ms", "?")
                    print(f"[PONG] Phone ONLINE (latency: {lat}ms)")
                else:
                    print(f"[FAIL] No response from {ip}")
                client.disconnect()
            else:
                print(f"[FAIL] Cannot reach {ip}")

        elif choice == "4":
            client = PhoneClient(ip, DEFAULT_PORT, timeout=5)
            if client.connect():
                client.stop_ring()
                print("[OK] Stop command sent.")
                client.disconnect()

        elif choice == "5":
            print("\n[EXIT] Goodbye!")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        # Try GUI first if Kivy is available
        if KIVY_AVAILABLE and GUI_AVAILABLE:
            launched = try_gui_first()
            if launched:
                sys.exit(0)

        # Fallback to console
        console_ring()

    except KeyboardInterrupt:
        print("\n\n[EXIT] Interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        print("\nTroubleshooting:")
        print("  1. Install deps: double-click install_deps.bat")
        print("  2. Or in PyCharm Terminal: pip install kivy colorama")
        print("  3. Check PC and phone are on same WiFi")
        input("\nPress Enter to exit...")
