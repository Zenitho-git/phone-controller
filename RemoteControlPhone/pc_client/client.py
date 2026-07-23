# -*- coding: utf-8 -*-
"""
PC Socket Client - Connect to phone and send commands
Features:
  - TCP connection management (auto-reconnect)
  - Heartbeat keepalive
  - Command send/receive
  - LAN auto-discovery
"""

import socket
import json
import time
import threading
import ipaddress
from datetime import datetime
import sys
import os

# Windows UTF-8 fix
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"

from common.protocol import (
    create_message, parse_message,
    CMD_RING, CMD_STOP_RING, CMD_STATUS, CMD_GET_INFO,
    CMD_FAKE_SHUTDOWN, CMD_WAKE_SCREEN, CMD_VIBRATE, CMD_SHUTDOWN,
    CMD_HEARTBEAT, CMD_SCREEN_ON, CMD_LOCK_SCREEN, CMD_PING,
    DEFAULT_PORT
)

# Local constants for framed messaging
MSG_END_MARKER = "||END||"
HEADER_SIZE = 10


class PhoneClient:
    """Socket client for remote phone control"""

    def __init__(self, host, port=DEFAULT_PORT, timeout=10, auto_reconnect=True):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.auto_reconnect = auto_reconnect
        self.socket = None
        self.connected = False
        self._lock = threading.Lock()
        self._heartbeat_thread = None
        self._stop_heartbeat = threading.Event()

    def connect(self):
        """Connect to phone"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            self.connected = True

            if self.auto_reconnect:
                self._start_heartbeat()

            return True
        except socket.timeout:
            print(f"[CONN] Timeout connecting to {self.host}:{self.port}")
            return False
        except ConnectionRefusedError:
            print(f"[CONN] Connection refused by {self.host}:{self.port}")
            print("       Phone APK may not be running")
            return False
        except Exception as e:
            print(f"[CONN] Error: {e}")
            return False

    def disconnect(self):
        """Disconnect from phone"""
        self._stop_heartbeat.set()
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None

    def _start_heartbeat(self):
        """Start background heartbeat thread"""
        self._stop_heartbeat.clear()
        self._heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop, daemon=True
        )
        self._heartbeat_thread.start()

    def _heartbeat_loop(self):
        """Send periodic heartbeats"""
        while not self._stop_heartbeat.is_set():
            if self.connected:
                try:
                    self.send_command(create_message(CMD_HEARTBEAT), expect_response=False)
                except:
                    pass
            self._stop_heartbeat.wait(15)  # Every 15 seconds

    def send_command(self, message_dict, expect_response=True, timeout=10):
        """Send a command and optionally wait for response"""
        if not self.connected and not self._reconnect():
            return None

        with self._lock:
            try:
                # Serialize message
                msg_json = json.dumps(message_dict, ensure_ascii=False)
                msg_bytes = msg_json.encode('utf-8')
                msg_length = len(msg_bytes)

                # Send header (length + marker)
                header = f"{msg_length:010d}{MSG_END_MARKER}".encode('utf-8')
                self.socket.sendall(header)
                self.socket.sendall(msg_bytes)

                if not expect_response:
                    return {"status": "SENT"}

                # Wait for response
                self.socket.settimeout(timeout)
                response_header = self._recv_exact(10 + len(MSG_END_MARKER))
                if not response_header:
                    self.connected = False
                    return None

                # Parse response length
                resp_marker = MSG_END_MARKER.encode('utf-8')
                if resp_marker not in response_header:
                    # Try reading more
                    response_header = self._recv_until(resp_marker, max_len=64)

                resp_json = self._recv_exact(msg_length)
                if resp_json:
                    return json.loads(resp_json.decode('utf-8'))

                return None

            except socket.timeout:
                print(f"[SEND] Timeout waiting for response from {self.host}")
                self.connected = False
                return None
            except Exception as e:
                print(f"[SEND] Error: {e}")
                self.connected = False
                return None

    def _recv_exact(self, length):
        """Receive exactly 'length' bytes"""
        buffer = b""
        while len(buffer) < length:
            try:
                chunk = self.socket.recv(length - len(buffer))
                if not chunk:
                    return None
                buffer += chunk
            except:
                return None
        return buffer

    def _recv_until(self, marker, max_len=1024):
        """Receive until marker is found"""
        buffer = b""
        while len(buffer) < max_len:
            try:
                chunk = self.socket.recv(1)
                if not chunk:
                    break
                buffer += chunk
                if buffer.endswith(marker):
                    break
            except:
                break
        return buffer

    def _reconnect(self):
        """Attempt to reconnect"""
        print(f"[RECONN] Attempting to reconnect to {self.host}...")
        try:
            if self.socket:
                self.socket.close()
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5)
            self.socket.connect((self.host, self.port))
            self.connected = True
            print(f"[RECONN] Success!")
            return True
        except:
            self.connected = False
            return False

    # ========== High-level commands ==========

    def ring(self, volume="max"):
        """Make phone ring at max volume"""
        msg = create_message(CMD_RING, {"volume": volume})
        return self.send_command(msg)

    def stop_ring(self):
        """Stop the ringing"""
        msg = create_message(CMD_STOP_RING)
        return self.send_command(msg)

    def get_status(self):
        """Get phone status"""
        msg = create_message(CMD_STATUS)
        return self.send_command(msg)

    def get_info(self):
        """Get device info"""
        msg = create_message(CMD_GET_INFO)
        return self.send_command(msg)

    def fake_shutdown(self):
        """Trigger fake shutdown on phone"""
        msg = create_message(CMD_FAKE_SHUTDOWN)
        return self.send_command(msg)

    def wake_phone(self):
        """Wake phone screen"""
        msg = create_message(CMD_WAKE_SCREEN)
        return self.send_command(msg)

    def vibrate(self, duration=3000):
        """Make phone vibrate"""
        msg = create_message(CMD_VIBRATE, {"duration": duration})
        return self.send_command(msg)

    def shutdown(self):
        """Real shutdown"""
        msg = create_message(CMD_SHUTDOWN)
        return self.send_command(msg)

    def ping(self):
        """Simple ping"""
        msg = create_message(CMD_PING)
        start = time.time()
        resp = self.send_command(msg, timeout=5)
        elapsed = (time.time() - start) * 1000
        if resp:
            resp["latency_ms"] = round(elapsed, 1)
        return resp

    def screen_on(self):
        """Turn screen on"""
        msg = create_message(CMD_SCREEN_ON)
        return self.send_command(msg)

    def lock_screen(self):
        """Lock phone screen"""
        msg = create_message(CMD_LOCK)
        return self.send_command(msg)


class NetworkScanner:
    """Scan local network for phone"""

    def __init__(self, port=DEFAULT_PORT):
        self.port = port

    def get_local_ip(self):
        """Get local IP address"""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
        except:
            ip = "192.168.1.1"
        finally:
            s.close()
        return ip

    def scan_network(self, timeout=2.0, max_threads=100):
        """Scan local /24 network for devices with port open"""
        local_ip = self.get_local_ip()
        parts = local_ip.split(".")
        if len(parts) != 4:
            return []

        prefix = f"{parts[0]}.{parts[1]}.{parts[2]}."
        print(f"[SCAN] Local IP: {local_ip}")
        print(f"[SCAN] Scanning {prefix}0/24 port {self.port}...")
        print(f"[SCAN] Timeout: {timeout}s per host")

        found = []
        threads = []
        results_lock = threading.Lock()

        def check_host(ip):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(timeout)
                result = s.connect_ex((ip, self.port))
                s.close()
                if result == 0:
                    with results_lock:
                        found.append(ip)
                        print(f"  [FOUND] {ip}:{self.port}")
            except:
                pass

        start_time = time.time()

        for i in range(1, 255):
            ip = f"{prefix}{i}"
            t = threading.Thread(target=check_host, args=(ip,), daemon=True)
            threads.append(t)
            t.start()

            # Throttle threads
            if len(threads) >= max_threads:
                for t in threads:
                    t.join(timeout=0.05)
                threads = [t for t in threads if t.is_alive()]

        # Wait for remaining
        for t in threads:
            t.join(timeout=timeout + 0.5)

        elapsed = time.time() - start_time
        print(f"\n[SCAN] Done in {elapsed:.1f}s. Found {len(found)} device(s).")
        return found

    def scan_fast(self, timeout=1.0):
        """Fast scan - check only common IPs first"""
        local_ip = self.get_local_ip()
        parts = local_ip.split(".")
        if len(parts) != 4:
            return self.scan_network(timeout)

        prefix = f"{parts[0]}.{parts[1]}.{parts[2]}."

        # Common router IPs and phone IPs
        common_ips = []
        for i in [1, 2, 100, 101, 102, 103, 104, 105]:
            common_ips.append(f"{prefix}{i}")
        for i in range(110, 160):
            common_ips.append(f"{prefix}{i}")
        for i in range(2, 30):
            common_ips.append(f"{prefix}{i}")

        print(f"[SCAN] Fast scan on {len(common_ips)} likely IPs...")

        found = []
        threads = []

        def check_host(ip):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(timeout)
                result = s.connect_ex((ip, self.port))
                s.close()
                if result == 0:
                    found.append(ip)
                    print(f"  [FOUND] {ip}:{self.port}")
            except:
                pass

        for ip in common_ips:
            t = threading.Thread(target=check_host, args=(ip,), daemon=True)
            threads.append(t)
            t.start()

        for t in threads:
            t.join(timeout=timeout + 0.5)

        print(f"[SCAN] Found {len(found)} device(s).")
        return found


if __name__ == "__main__":
    # Quick test: scan and connect
    scanner = NetworkScanner()
    found = scanner.scan_fast()

    if found:
        ip = found[0]
        print(f"\n[TEST] Connecting to {ip}...")
        client = PhoneClient(ip)
        if client.connect():
            resp = client.ping()
            if resp:
                print(f"[TEST] Pong! Latency: {resp.get('latency_ms', '?')}ms")
            client.disconnect()
    else:
        print("\n[TEST] No phone found. Make sure:")
        print("  1. Phone and PC are on same WiFi")
        print("  2. Phone APK is running")
        print("  3. Firewall allows port 9527")
