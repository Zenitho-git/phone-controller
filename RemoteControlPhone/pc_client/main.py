# -*- coding: utf-8 -*-
"""
PC Control Panel - GUI Version (Kivy)
Windows compatible - all text in English to avoid encoding issues
"""

import sys
import os

# Windows UTF-8 fix
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import platform

# Set window size for desktop
if platform != "android":
    Window.size = (480, 700)

from common.protocol import CMD_RING, CMD_STOP_RING, CMD_STATUS, CMD_GET_INFO
from common.protocol import CMD_FAKE_SHUTDOWN, CMD_WAKE_SCREEN, CMD_VIBRATE, CMD_SHUTDOWN
from common.protocol import CMD_PING, CMD_SCREEN_ON, CMD_LOCK_SCREEN, DEFAULT_PORT
from pc_client.client import PhoneClient

# Dark theme colors
BG_DARK = (0.12, 0.12, 0.15, 1)
BG_CARD = (0.18, 0.18, 0.22, 1)
BG_BUTTON = (0.22, 0.22, 0.28, 1)
BG_BUTTON_BLUE = (0.2, 0.4, 0.8, 1)
BG_BUTTON_RED = (0.8, 0.2, 0.2, 1)
BG_BUTTON_GREEN = (0.2, 0.6, 0.3, 1)
TEXT_WHITE = (0.95, 0.95, 0.95, 1)
TEXT_GRAY = (0.6, 0.6, 0.65, 1)
TEXT_GREEN = (0.3, 0.9, 0.4, 1)
TEXT_RED = (0.9, 0.3, 0.3, 1)
TEXT_YELLOW = (0.9, 0.8, 0.2, 1)


class ControlPanel(BoxLayout):
    """Main control panel widget"""

    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=15, spacing=10, **kwargs)

        self.client = None
        self.connected = False

        # ===== Connection Section =====
        conn_section = BoxLayout(
            orientation='vertical', size_hint_y=None, height=130,
            padding=10, spacing=8
        )
        conn_section.canvas.before.add_callback = None

        with conn_section.canvas.before:
            from kivy.graphics import Color, Rectangle
            Color(*BG_CARD)
            self._conn_rect = Rectangle(
                pos=conn_section.pos,
                size=conn_section.size
            )
            conn_section.bind(pos=self._update_rect, size=self._update_rect)

        title = Label(
            text="[b]PHONE CONTROLLER[/b]",
            markup=True,
            size_hint_y=None, height=30,
            color=TEXT_WHITE, font_size=20
        )
        conn_section.add_widget(title)

        # IP input row
        ip_row = BoxLayout(size_hint_y=None, height=40, spacing=8)
        ip_label = Label(
            text="IP:", size_hint_x=None, width=35,
            color=TEXT_GRAY, font_size=16
        )
        self.ip_input = TextInput(
            text="192.168.1.100",
            multiline=False, size_hint_x=0.5,
            foreground_color=TEXT_WHITE,
            background_color=BG_BUTTON,
            font_size=15, padding_y=8
        )
        self.port_input = TextInput(
            text=str(DEFAULT_PORT),
            multiline=False, size_hint_x=0.25,
            foreground_color=TEXT_WHITE,
            background_color=BG_BUTTON,
            font_size=15, padding_y=8
        )
        ip_row.add_widget(ip_label)
        ip_row.add_widget(self.ip_input)
        ip_row.add_widget(Label(text="Port:", size_hint_x=None, width=45, color=TEXT_GRAY))
        ip_row.add_widget(self.port_input)
        conn_section.add_widget(ip_row)

        # Connect button
        self.connect_btn = Button(
            text="CONNECT",
            size_hint_y=None, height=42,
            background_color=BG_BUTTON_BLUE,
            color=TEXT_WHITE, font_size=16, bold=True
        )
        self.connect_btn.bind(on_press=self.toggle_connection)
        conn_section.add_widget(self.connect_btn)

        self.add_widget(conn_section)

        # ===== Status Bar =====
        self.status_label = Label(
            text="[Not Connected] Enter phone IP and click CONNECT",
            markup=True,
            size_hint_y=None, height=30,
            color=TEXT_GRAY, font_size=13
        )
        self.add_widget(self.status_label)

        # ===== Control Buttons =====
        btn_section = GridLayout(
            cols=2, spacing=10, size_hint_y=None, height=340
        )

        self.btn_ring = self._make_button("RING PHONE", BG_BUTTON_RED, self.do_ring)
        self.btn_stop = self._make_button("STOP RING", BG_BUTTON, self.do_stop)
        self.btn_status = self._make_button("GET STATUS", BG_BUTTON_BLUE, self.do_status)
        self.btn_wake = self._make_button("WAKE SCREEN", BG_BUTTON_GREEN, self.do_wake)
        self.btn_vibrate = self._make_button("VIBRATE", BG_BUTTON, self.do_vibrate)
        self.btn_fake_off = self._make_button("FAKE SHUTDOWN", BG_BUTTON, self.do_fake_off)
        self.btn_lock = self._make_button("LOCK SCREEN", BG_BUTTON, self.do_lock)
        self.btn_shutdown = self._make_button("REAL SHUTDOWN", (0.6, 0.1, 0.1, 1), self.do_shutdown)

        btns = [
            self.btn_ring, self.btn_stop,
            self.btn_status, self.btn_wake,
            self.btn_vibrate, self.btn_fake_off,
            self.btn_lock, self.btn_shutdown,
        ]
        for b in btns:
            btn_section.add_widget(b)

        self.add_widget(btn_section)

        # ===== Log Area =====
        log_label = Label(
            text="[b]LOG[/b]", markup=True,
            size_hint_y=None, height=25,
            color=TEXT_GRAY, font_size=13
        )
        self.add_widget(log_label)

        self.log_view = ScrollView(size_hint_y=1)
        self.log_text = Label(
            text="",
            markup=True,
            size_hint_y=None,
            color=TEXT_GRAY, font_size=12,
            halign='left', valign='top'
        )
        self.log_text.bind(texture_size=self.log_text.setter('size'))
        self.log_view.add_widget(self.log_text)
        self.add_widget(self.log_view)

        # Start status timer
        Clock.schedule_interval(self._status_tick, 5.0)

    def _update_rect(self, instance, value):
        self._conn_rect.pos = instance.pos
        self._conn_rect.size = instance.size

    def _make_button(self, text, color, callback):
        btn = Button(
            text=text,
            size_hint_y=None, height=60,
            background_color=color,
            color=TEXT_WHITE, font_size=14, bold=True
        )
        btn.bind(on_press=callback)
        return btn

    def _log(self, msg, color="gray"):
        color_map = {
            "green": "3cff3c",
            "red": "ff3c3c",
            "yellow": "ffe03c",
            "blue": "3c8cff",
            "gray": "999999",
        }
        hex_color = color_map.get(color, "999999")
        timestamp = __import__('datetime').datetime.now().strftime("%H:%M:%S")
        new_line = f"[color={hex_color}][{timestamp}] {msg}[/color]\n"
        current = self.log_text.text or ""
        self.log_text.text = current + new_line
        # Auto-scroll
        self.log_text.height = self.log_text.texture_size[1] + 20

    def _set_status(self, text, color="gray"):
        color_map = {
            "green": "3cff3c", "red": "ff3c3c",
            "yellow": "ffe03c", "gray": "999999",
        }
        hex_c = color_map.get(color, "999999")
        self.status_label.text = f"[color={hex_c}]{text}[/color]"

    def toggle_connection(self, *args):
        if self.connected:
            self._disconnect()
        else:
            self._connect()

    def _connect(self):
        ip = self.ip_input.text.strip()
        try:
            port = int(self.port_input.text.strip())
        except:
            port = DEFAULT_PORT

        if not ip:
            self._log("IP address is empty!", "red")
            return

        self._log(f"Connecting to {ip}:{port}...", "blue")
        self._set_status(f"Connecting to {ip}...", "yellow")

        client = PhoneClient(ip, port, timeout=8)

        def do_connect(dt):
            if client.connect():
                self.client = client
                self.connected = True
                Clock.schedule_once(lambda dt: self._on_connected())
            else:
                Clock.schedule_once(lambda dt: self._on_connect_failed())

        Clock.schedule_once(do_connect, 0)

    def _on_connected(self):
        self._log(f"Connected successfully!", "green")
        self._set_status(f"Connected to {self.ip_input.text}", "green")
        self.connect_btn.text = "DISCONNECT"
        self.connect_btn.background_color = BG_BUTTON_RED

        # Auto-get status
        self.do_status()

    def _on_connect_failed(self):
        self._log("Connection FAILED!", "red")
        self._log("Check: 1) Same WiFi 2) APK running 3) Firewall", "yellow")
        self._set_status("Connection failed", "red")

    def _disconnect(self):
        if self.client:
            self.client.disconnect()
            self.client = None
        self.connected = False
        self._log("Disconnected", "gray")
        self._set_status("Not connected", "gray")
        self.connect_btn.text = "CONNECT"
        self.connect_btn.background_color = BG_BUTTON_BLUE

    def _ensure_connected(self):
        if not self.connected or not self.client:
            self._log("Not connected! Click CONNECT first.", "red")
            return False
        return True

    def do_ring(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending RING command (MAX volume)...", "red")
        resp = self.client.ring(volume="max")
        if resp and resp.get("status") == "OK":
            self._log(">>> PHONE IS RINGING! <<<", "red")
        else:
            msg = resp.get("message", "No response") if resp else "No response"
            self._log(f"Ring failed: {msg}", "red")

    def do_stop(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending STOP RING...", "blue")
        resp = self.client.stop_ring()
        if resp and resp.get("status") == "OK":
            self._log("Ringing stopped.", "green")
        else:
            self._log("Stop command sent (no confirmation).", "yellow")

    def do_status(self, *args):
        if not self._ensure_connected():
            return
        self._log("Requesting status...", "blue")
        resp = self.client.get_status()
        if resp and resp.get("status") == "OK":
            data = resp.get("data", {})
            self._log(f"Phone status: {data}", "green")
        else:
            self._log("Status request failed.", "red")

    def do_wake(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending WAKE...", "blue")
        resp = self.client.wake_phone()
        if resp and resp.get("status") == "OK":
            self._log("Wake command sent!", "green")
        else:
            self._log("Wake failed.", "red")

    def do_vibrate(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending VIBRATE (3s)...", "blue")
        resp = self.client.vibrate(3000)
        if resp and resp.get("status") == "OK":
            self._log("Vibrating!", "green")
        else:
            self._log("Vibrate failed.", "red")

    def do_fake_off(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending FAKE SHUTDOWN...", "yellow")
        resp = self.client.fake_shutdown()
        if resp and resp.get("status") == "OK":
            self._log("Fake shutdown activated on phone.", "green")
        else:
            self._log("Command failed.", "red")

    def do_lock(self, *args):
        if not self._ensure_connected():
            return
        self._log("Sending LOCK SCREEN...", "blue")
        resp = self.client.lock_screen()
        if resp and resp.get("status") == "OK":
            self._log("Screen locked.", "green")
        else:
            self._log("Lock failed.", "red")

    def do_shutdown(self, *args):
        if not self._ensure_connected():
            return

        # Confirm popup
        content = BoxLayout(orientation='vertical', padding=20, spacing=15)
        content.add_widget(Label(
            text="[color=ff3c3c][b]WARNING![/b][/color]\n\n"
                 "This will SHUT DOWN the phone completely.\n"
                 "Are you sure?",
            markup=True, color=TEXT_WHITE, font_size=15
        ))
        btn_row = BoxLayout(size_hint_y=None, height=45, spacing=10)
        yes_btn = Button(text="YES, SHUTDOWN", background_color=BG_BUTTON_RED, color=TEXT_WHITE)
        no_btn = Button(text="CANCEL", background_color=BG_BUTTON, color=TEXT_WHITE)
        btn_row.add_widget(yes_btn)
        btn_row.add_widget(no_btn)
        content.add_widget(btn_row)

        popup = Popup(title="Confirm Shutdown", content=content, size_hint=(0.8, 0.4))

        def on_yes(*args):
            popup.dismiss()
            self._log("Sending SHUTDOWN...", "red")
            resp = self.client.shutdown()
            if resp and resp.get("status") == "OK":
                self._log("Shutdown command sent!", "green")
            else:
                self._log("Shutdown failed.", "red")

        def on_no(*args):
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=on_no)
        popup.open()

    def _status_tick(self, dt):
        if self.connected and self.client:
            # Silent ping to keep connection alive
            try:
                resp = self.client.ping()
                if not resp:
                    self._log("Connection lost!", "red")
                    self._disconnect()
            except:
                self._log("Heartbeat failed!", "red")
                self._disconnect()


class RemoteControlApp(App):
    """Main Kivy application"""

    def build(self):
        self.title = "Phone Controller"
        Window.clearcolor = BG_DARK
        return ControlPanel()

    def on_stop(self):
        # Cleanup
        panel = self.root
        if panel and panel.client:
            panel.client.disconnect()


if __name__ == "__main__":
    try:
        RemoteControlApp().run()
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("  1. pip install kivy")
        print("  2. Make sure all project files are intact")
        input("\nPress Enter to exit...")
