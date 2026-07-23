# -*- coding: utf-8 -*-
"""
Console Mode - Command-line controller for Windows
Run via: python pc_client/console_main.py
or double-click launch_console.bat
"""

import sys
import os
import time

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

from common.protocol import (
    CMD_RING, CMD_STOP_RING, CMD_STATUS, CMD_GET_INFO,
    CMD_FAKE_SHUTDOWN, CMD_WAKE_SCREEN, CMD_VIBRATE, CMD_SHUTDOWN,
    CMD_PING, CMD_SCREEN_ON, CMD_LOCK_SCREEN, DEFAULT_PORT
)
from pc_client.client import PhoneClient

# ANSI colors
C = {
    "RED": "\033[91m", "GREEN": "\033[92m", "YELLOW": "\033[93m",
    "BLUE": "\033[94m", "MAGENTA": "\033[95m", "CYAN": "\033[96m",
    "WHITE": "\033[97m", "BOLD": "\033[1m", "RESET": "\033[0m",
}


def color(text, color_name):
    return f"{C.get(color_name, '')}{text}{C['RESET']}"


def print_banner():
    print()
    print(color("=" * 55, "CYAN"))
    print(color("   PHONE REMOTE CONTROLLER - Console Mode v1.0", "BOLD"))
    print(color("=" * 55, "CYAN"))
    print(color("  Commands: ring | stop | status | ping | wake |", "WHITE"))
    print(color("            vibrate | fakeoff | lock | shutdown | scan | help | quit", "WHITE"))
    print(color("=" * 55, "CYAN"))
    print()


def print_help():
    print()
    print(color("  Available Commands:", "BOLD"))
    print(color("  ─────────────────────────────────────", "WHITE"))
    print(f"  {color('ring', 'RED'):10s} - Make phone ring at MAX volume")
    print(f"  {color('stop', 'YELLOW'):10s} - Stop the ringing")
    print(f"  {color('status', 'BLUE'):10s} - Get phone status")
    print(f"  {color('ping', 'GREEN'):10s} - Check if phone is online")
    print(f"  {color('wake', 'CYAN'):10s} - Wake phone screen")
    print(f"  {color('vibrate', 'MAGENTA'):10s} - Make phone vibrate")
    print(f"  {color('fakeoff', 'YELLOW'):10s} - Trigger fake shutdown")
    print(f"  {color('lock', 'WHITE'):10s} - Lock phone screen")
    print(f"  {color('shutdown','RED'):10s} - REAL shutdown (dangerous!)")
    print(f"  {color('scan', 'GREEN'):10s} - Scan network for phone")
    print(f"  {color('connect', 'BLUE'):10s} - Connect to IP (connect 192.168.1.100)")
    print(f"  {color('help', 'CYAN'):10s} - Show this help")
    print(f"  {color('quit', 'RED'):10s} - Exit program")
    print()


def do_ring(client):
    print(color("\n  [RING] Sending ring command...", "RED"))
    resp = client.ring(volume="max")
    if resp and resp.get("status") == "OK":
        print(color("  >>> PHONE IS RINGING AT MAX VOLUME! <<<", "RED"))
        print(color("  >>> GO FIND IT! <<<", "BOLD"))
    else:
        msg = resp.get("message", "No response") if resp else "Connection failed"
        print(color(f"  [FAIL] {msg}", "YELLOW"))


def do_stop(client):
    print(color("\n  [STOP] Sending stop...", "YELLOW"))
    resp = client.stop_ring()
    if resp and resp.get("status") == "OK":
        print(color("  [OK] Ringing stopped.", "GREEN"))
    else:
        print(color("  [SENT] Stop command sent (no confirmation).", "YELLOW"))


def do_status(client):
    print(color("\n  [STATUS] Querying...", "BLUE"))
    resp = client.get_status()
    if resp and resp.get("status") == "OK":
        data = resp.get("data", {})
        print(color("  ───────────────────────", "WHITE"))
        for k, v in data.items():
            print(f"    {k:20s}: {color(str(v), 'GREEN')}")
        print(color("  ───────────────────────", "WHITE"))
    else:
        print(color("  [FAIL] No response.", "YELLOW"))


def do_ping(client):
    print(color("\n  [PING] Testing connection...", "GREEN"))
    resp = client.ping()
    if resp and resp.get("status") == "OK":
        latency = resp.get("latency_ms", "?")
        print(color(f"  [PONG] Phone is ONLINE (latency: {latency}ms)", "GREEN"))
    else:
        print(color("  [FAIL] Phone not reachable.", "RED"))


def do_wake(client):
    print(color("\n  [WAKE] Sending wake...", "CYAN"))
    resp = client.wake_phone()
    if resp and resp.get("status") == "OK":
        print(color("  [OK] Wake command sent.", "GREEN"))
    else:
        print(color("  [FAIL] Command failed.", "YELLOW"))


def do_vibrate(client):
    print(color("\n  [VIBRATE] Vibrating 3s...", "MAGENTA"))
    resp = client.vibrate(3000)
    if resp and resp.get("status") == "OK":
        print(color("  [OK] Vibrating!", "GREEN"))
    else:
        print(color("  [FAIL] Command failed.", "YELLOW"))


def do_fakeoff(client):
    print(color("\n  [FAKEOFF] Triggering fake shutdown...", "YELLOW"))
    resp = client.fake_shutdown()
    if resp and resp.get("status") == "OK":
        print(color("  [OK] Fake shutdown activated.", "GREEN"))
    else:
        print(color("  [FAIL] Command failed.", "YELLOW"))


def do_lock(client):
    print(color("\n  [LOCK] Locking screen...", "WHITE"))
    resp = client.lock_screen()
    if resp and resp.get("status") == "OK":
        print(color("  [OK] Screen locked.", "GREEN"))
    else:
        print(color("  [FAIL] Command failed.", "YELLOW"))


def do_shutdown(client):
    print(color("\n  [WARNING] This will COMPLETELY shut down the phone!", "RED"))
    confirm = input(color("  Type 'YES' to confirm: ", "RED"))
    if confirm == "YES":
        resp = client.shutdown()
        if resp and resp.get("status") == "OK":
            print(color("  [OK] Shutdown command sent.", "GREEN"))
        else:
            print(color("  [FAIL] Command failed.", "YELLOW"))
    else:
        print(color("  [CANCEL] Shutdown aborted.", "YELLOW"))


def do_scan():
    print(color("\n  [SCAN] Scanning network...", "GREEN"))
    from pc_client.client import NetworkScanner
    scanner = NetworkScanner()
    found = scanner.scan_fast(timeout=1.5)
    if found:
        print(color(f"\n  Found {len(found)} device(s):", "GREEN"))
        for i, ip in enumerate(found, 1):
            print(f"    [{i}] {color(ip, 'CYAN')}")
        return found
    else:
        print(color("  No devices found.", "YELLOW"))
        return []


def main():
    """Main console loop"""
    print_banner()

    # Get IP
    default_ip = "192.168.1.100"
    ip = input(f"  Enter phone IP [{default_ip}]: ").strip() or default_ip
    port = DEFAULT_PORT

    print(color(f"\n  [INIT] Connecting to {ip}:{port}...", "BLUE"))

    client = PhoneClient(ip, port, timeout=8)

    if not client.connect():
        print(color(f"  [FAIL] Cannot connect to {ip}:{port}", "RED"))
        print(color("         Check: 1) Same WiFi 2) APK running 3) Firewall", "YELLOW"))
        print()
        retry = input("  Try scan instead? [y/N]: ").strip().lower()
        if retry == "y":
            found = do_scan()
            if found:
                ip = found[0]
                print(color(f"  Using {ip}", "GREEN"))
                client = PhoneClient(ip, port)
                client.connect()
            else:
                print(color("  No devices found. Exiting.", "RED"))
                return
        else:
            return

    if client.connected:
        print(color(f"  [OK] Connected to {ip}!", "GREEN"))
    else:
        print(color("  [FAIL] Connection failed.", "RED"))
        return

    print_help()

    # Main command loop
    while client.connected:
        try:
            cmd = input(color(f"  [{ip}]> ", "CYAN")).strip().lower()

            if cmd in ("quit", "exit", "q"):
                break
            elif cmd == "help" or cmd == "?":
                print_help()
            elif cmd == "ring":
                do_ring(client)
            elif cmd == "stop":
                do_stop(client)
            elif cmd == "status":
                do_status(client)
            elif cmd == "ping":
                do_ping(client)
            elif cmd == "wake":
                do_wake(client)
            elif cmd == "vibrate":
                do_vibrate(client)
            elif cmd == "fakeoff":
                do_fakeoff(client)
            elif cmd == "lock":
                do_lock(client)
            elif cmd == "shutdown":
                do_shutdown(client)
            elif cmd == "scan":
                found = do_scan()
                if found:
                    ip = found[0]
                    client.disconnect()
                    client = PhoneClient(ip, port)
                    client.connect()
            elif cmd.startswith("connect"):
                parts = cmd.split()
                if len(parts) > 1:
                    new_ip = parts[1]
                    client.disconnect()
                    client = PhoneClient(new_ip, port)
                    if client.connect():
                        ip = new_ip
                        print(color(f"  [OK] Connected to {ip}", "GREEN"))
                    else:
                        print(color(f"  [FAIL] Cannot connect to {new_ip}", "RED"))
                else:
                    print("  Usage: connect <ip_address>")
            elif cmd == "":
                continue
            else:
                print(color(f"  Unknown command: {cmd}", "YELLOW"))
                print("  Type 'help' for available commands.")

        except KeyboardInterrupt:
            print(color("\n\n  [EXIT] Interrupted by user.", "YELLOW"))
            break
        except Exception as e:
            print(color(f"  [ERROR] {e}", "RED"))

    # Cleanup
    client.disconnect()
    print(color("\n  [BYE] Disconnected. Goodbye!\n", "BLUE"))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("  1. pip install kivy colorama")
        print("  2. Check phone and PC are on same WiFi")
        input("\nPress Enter to exit...")
