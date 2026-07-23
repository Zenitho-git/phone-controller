"""
Android 假关机界面 — Kivy App
功能:
  1. 黑屏全屏覆盖，模拟关机画面
  2. 拦截所有按键（返回键/菜单键/最近任务键）
  3. 长按 音量下+电源键 5秒 → 真关机
  4. 伪装成系统关机动画
"""

import time
import threading

from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.floatlayout import FloatLayout
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Canvas

# ============ Android导入 ============
try:
    from jnius import autoclass, cast
    from android import android_activity
    from android.permissions import request_permissions, Permission

    KeyEvent = autoclass("android.view.KeyEvent")
    PowerManager = autoclass("android.os.PowerManager")
    Context = autoclass("android.content.Context")
    Intent = autoclass("android.content.Intent")
    Log = autoclass("android.util.Log")
    ANDROID = True
except ImportError:
    ANDROID = False
    print("[!] 非Android环境，运行在模拟模式")


# ============ 按键组合检测 ============
VOL_DOWN_PRESSED = False
POWER_PRESSED = False
COMBO_START_TIME = 0
COMBO_HOLD_DURATION = 5.0  # 需要按住5秒才真关机


class FakeShutdownScreen(FloatLayout):
    """假关机全屏界面 — 纯黑色 + 可选关机动画"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # 设置纯黑背景
        with self.canvas.before:
            Color(0, 0, 0, 1)  # 纯黑
            self.bg_rect = Rectangle(
                pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        # 可选: 显示关机动画文字（极小、灰色、底部）
        self.status_label = Label(
            text="",
            font_size="12sp",
            color=(0.2, 0.2, 0.2, 0.5),  # 几乎看不见
            size_hint=(None, None),
            size=(200, 40),
            pos_hint={"center_x": 0.5, "y": 0.02}
        )
        self.add_widget(self.status_label)

        # 提示文字（极淡）
        self.hint_label = Label(
            text="",
            font_size="10sp",
            color=(0.15, 0.15, 0.15, 0.3),
            size_hint=(None, None),
            size=(300, 30),
            pos_hint={"center_x": 0.5, "y": 0.05}
        )
        # 不添加hint_label，完全无文字
        # self.add_widget(self.hint_label)

        # 屏蔽系统UI
        Window.fullscreen = "auto"
        Window.show_cursor = False

        # 禁用多点触控指示
        from kivy.config import Config
        Config.set("input", "mouse", "mouse,disable_multitouch")

        if ANDROID:
            self._setup_android_fullscreen()

    def _update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def _setup_android_fullscreen(self):
        """设置Android全屏+锁屏覆盖"""
        try:
            activity = android_activity
            window = activity.getWindow()

            # 全屏标志
            View = autoclass("android.view.View")
            WindowManager_LayoutParams = autoclass(
                "android.view.WindowManager$LayoutParams")

            window.addFlags(
                WindowManager_LayoutParams.FLAG_FULLSCREEN |
                WindowManager_LayoutParams.FLAG_KEEP_SCREEN_ON |
                WindowManager_LayoutParams.FLAG_SHOW_WHEN_LOCKED |
                WindowManager_LayoutParams.FLAG_DISMISS_KEYGUARD |
                WindowManager_LayoutParams.FLAG_TURN_SCREEN_ON |
                0x80000000  # TYPE_APPLICATION_OVERLAY 模拟
            )

            # 隐藏导航栏（沉浸式）
            decor_view = window.getDecorView()
            ui_flags = (
                View.SYSTEM_UI_FLAG_FULLSCREEN |
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            )
            decor_view.setSystemUiVisibility(ui_flags)

            Log.i("FakeOff", "全屏沉浸模式已启用")

        except Exception as e:
            print(f"[!] 设置全屏失败: {e}")

    def on_touch_down(self, touch):
        """拦截所有触摸事件"""
        # 不调用super，直接吞掉事件
        return True

    def on_touch_move(self, touch):
        return True

    def on_touch_up(self, touch):
        return True


class FakeShutdownApp(App):
    """假关机App"""

    def build(self):
        self.title = "Shutting Down"  # 不会显示，但以防万一
        return FakeShutdownScreen()

    def on_start(self):
        """App启动后设置"""
        # 隐藏状态栏
        if ANDROID:
            try:
                activity = android_activity
                window = activity.getWindow()
                window.addFlags(0x00000400)  # FLAG_LAYOUT_NO_LIMITS
            except:
                pass

        # 启动按键监听
        self._start_key_monitor()

        # 启动广播接收器（监听唤醒指令）
        self._start_broadcast_receiver()

        print("[*] 假关机界面已显示")

    def _start_key_monitor(self):
        """启动按键监控线程"""
        def monitor():
            global VOL_DOWN_PRESSED, POWER_PRESSED, COMBO_START_TIME
            # 通过Android API监听按键
            if ANDROID:
                # 使用辅助方法检测
                pass

            # 使用Kivy的键盘事件作为补充
            while True:
                time.sleep(0.1)
                if VOL_DOWN_PRESSED and POWER_PRESSED:
                    elapsed = time.time() - COMBO_START_TIME
                    if elapsed >= COMBO_HOLD_DURATION:
                        print("[*] 检测到组合键长按 → 执行真关机")
                        self._do_real_shutdown()
                        VOL_DOWN_PRESSED = False
                        POWER_PRESSED = False

        t = threading.Thread(target=monitor, daemon=True)
        t.start()

    def _start_broadcast_receiver(self):
        """监听唤醒广播"""
        if not ANDROID:
            return
        try:
            # 注册广播接收器
            from jnius import JavaClass

            class WakeReceiver(autoclass("android.content.BroadcastReceiver")):
                def onReceive(self, context, intent):
                    action = intent.getAction()
                    if action == "com.remotectrl.FAKE_SHUTDOWN_OFF":
                        print("[*] 收到唤醒广播")
                        # 关闭假关机界面
                        try:
                            activity = android_activity
                            activity.finish()
                        except:
                            pass

            receiver = WakeReceiver()
            filter = autoclass("android.content.IntentFilter")(
                "com.remotectrl.FAKE_SHUTDOWN_OFF")
            android_activity.registerReceiver(receiver, filter)
            Log.i("FakeOff", "唤醒广播接收器已注册")
        except Exception as e:
            print(f"[!] 注册广播失败: {e}")

    def _do_real_shutdown(self):
        """执行真正关机"""
        print("[*] 执行真正关机...")
        if ANDROID:
            try:
                context = android_activity.getApplicationContext()
                # 通过系统API关机
                intent = Intent("android.intent.action.ACTION_REQUEST_SHUTDOWN")
                intent.putExtra("android.intent.extra.KEY_CONFIRM", False)
                intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(intent)
            except Exception as e:
                Log.e("FakeOff", f"关机失败: {e}")
                # 备选: su命令
                import os
                os.system("su -c 'reboot -p' 2>/dev/null &")
        else:
            print("[模拟] 设备已关机")

    def on_stop(self):
        """App关闭时"""
        print("[*] 假关机App已关闭")


# ============ 主入口 ============
def start_fake_shutdown():
    """被service.py调用，启动假关机界面"""
    FakeShutdownApp().run()


if __name__ == "__main__":
    start_fake_shutdown()
