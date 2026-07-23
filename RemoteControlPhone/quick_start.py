# -*- coding: utf-8 -*-
"""
Quick Start - One-click ring from PC
Simplest usage:
  python quick_start.py
  or double-click launch_ring.bat

No Chinese in print statements to avoid Windows encoding issues.
"""

import sys
import os
import time
import socket
import json

# Windows UTF-8 fix
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from common.protocol import (
    create_message, CMD_RING, CMD_STATUS, CMD_STOP_RING,
    CMD_PING, DEFAULT_PORT
)
from pc_client.client import PhoneClient

# Use only ASCII in all output to avoid encoding issues
BANNER = r"""
========================================================
       PHONE RING CONTROLLER  v1.0.0
========================================================
  Scan network -> Find phone -> Make it ring!
  (Make sure PC and phone are on same WiFi)
========================================================
"""

MENU = r"""
  [1] Quick Ring (find phone + ring)
  [2] Enter IP manually
  [3] Ping phone
  [4] Stop ring
  [5] Exit
"""


def scan_network():
    """Quick scan for phone on local network"""
    print("\n[SCAN] Looking for phone on local network...")
    print("[SCAN] Checking common IP addresses...\n")

    # Get local IP
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    except:
        local_ip = "192.168.1.1"
    finally:
        s.close()

    print(f"[SCAN] Your IP: {local_ip}")

    # Extract network prefix
    parts = local_ip.split(".")
    if len(parts) == 4:
        prefix = f"{parts[0]}.{parts[1]}.{parts[2]}."
    else:
        prefix = "192.168.1."

    print(f"[SCAN] Scanning {prefix}0/24 on port {DEFAULT_PORT}...")
    print("[SCAN] This may take 10-30 seconds...\n")

    found = []

    # Quick ping-like check using socket connect
    import threading
    results = []

    def check_ip(ip):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            result = s.connect_ex((ip, DEFAULT_PORT))
            s.close()
            if result == 0:
                results.append(ip)
        except:
            pass

    threads = []
    for i in range(1, 255):
        ip = f"{prefix}{i}"
        t = threading.Thread(target=check_ip, args=(ip,))
        t.daemon = True
        t.start()
        threads.append(t)
        # Limit concurrent threads
        if len(threads) >= 50:
            for t in threads:
                t.join(timeout=0.1)
            threads = [t for t in threads if t.is_alive()]

    # Wait for remaining
    for t in threads:
        t.join(timeout=2)

    found = results[:5]  # Limit to 5 results

    if found:
        print(f"\n[FOUND] {len(found)} device(s) responding on port {DEFAULT_PORT}:")
        for i, ip in enumerate(found, 1):
            print(f"  [{i}] {ip}")
        return found
    else:
        print(f"\n[NOT FOUND] No phone detected on {prefix}0/24")
        print("Try manual IP entry instead.")
        return []


def select_phone(found_list):
    """Let user select or enter phone IP"""
    if not found_list:
        ip = input("\nEnter phone IP address: ").strip()
        return ip if ip else None

    if len(found_list) == 1:
        print(f"\nUsing: {found_list[0]}")
        return found_list[0]

    choice = input(f"\nSelect phone [1-{len(found_list)}] or enter IP: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(found_list):
        return found_list[int(choice) - 1]

    # User entered custom IP
    return choice if choice else None


def ring_phone(ip):
    """Connect and send ring command"""
    print(f"\n[RING] Connecting to {ip}:{DEFAULT_PORT}...")

    client = PhoneClient(ip, DEFAULT_PORT)

    # Try to connect
    if not client.connect():
        print(f"[FAIL] Cannot connect to {ip}")
        print("Check: 1) Phone is on same WiFi  2) APK is running  3) Firewall allows port 9527")
        return False

    print(f"[OK] Connected to {ip}!")

    # Send ring command
    print("[RING] Sending RING command at MAX volume...")
    response = client.send_command(create_message(CMD_RING, {"volume": "max"}))

    if response and response.get("status") == "OK":
        print("\n" + "="*55)
        print("  >>> PHONE IS RINGING AT MAX VOLUME! <<<")
        print("  >>> Go find it!                    <<<")
        print("="*55)
        print("\nPress Enter to STOP the ringing...")
        input()

        # Send stop
        client.send_command(create_message(CMD_STOP_RING))
        print("[OK] Ringing stopped.")
        client.disconnect()
        return True
    else:
        msg = response.get("message", "Unknown error") if response else "No response"
        print(f"[FAIL] Ring command failed: {msg}")
        client.disconnect()
        return False


def ping_phone(ip):
    """Check if phone is reachable"""
    print(f"\n[PING] Testing {ip}:{DEFAULT_PORT}...")

    client = PhoneClient(ip, DEFAULT_PORT, timeout=5)
    if client.connect():
        response = client.send_command(create_message(CMD_PING))
        if response and response.get("status") == "OK":
            print(f"[PONG] Phone is ONLINE at {ip}")
            if "data" in response:
                info = response["data"]
                for k, v in info.items():
                    print(f"  {k}: {v}")
        else:
            print(f"[WARN] Connected but unexpected response")
        client.disconnect()
    else:
        print(f"[FAIL] Cannot reach {ip}")
        print("  Phone may be off, not on WiFi, or APK not running")


def stop_ring(ip):
    """Send stop ring command"""
    print(f"\n[STOP] Sending stop to {ip}...")
    client = PhoneClient(ip, DEFAULT_PORT)
    if client.connect():
        client.send_command(create_message(CMD_STOP_RING))
        print("[OK] Stop command sent.")
        client.disconnect()
    else:
        print(f"[FAIL] Cannot connect to {ip}")


def main():
    """Main entry point"""
    print(BANNER)

    # Quick auto-scan
    found = scan_network()

    # Select phone
    ip = select_phone(found)
    if not ip:
        print("\nNo IP selected. Exiting.")
        return

    print(f"\n[READY] Target: {ip}")

    while True:
        print(MENU)
        choice = input("Choice [1]: ").strip() or "1"

        if choice == "1":
            ring_phone(ip)
        elif choice == "2":
            new_ip = input("Enter phone IP: ").strip()
            if new_ip:
                ip = new_ip
                print(f"[OK] Target changed to {ip}")
        elif choice == "3":
            ping_phone(ip)
        elif choice == "4":
            stop_ring(ip)
        elif choice == "5":
            print("\n[EXIT] Goodbye!")
            break
        else:
            print("Invalid choice.")

        print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[EXIT] Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        print("\nTroubleshooting:")
        print("  1. pip install kivy colorama")
        print("  2. Check phone and PC are on same WiFi")
        print("  3. Make sure APK is installed and running on phone")
        input("\nPress Enter to exit...")
