"""
Android 后台服务 — 基于 Kivy + Plyer + Python-for-Android
功能:
  1. Socket服务端，监听电脑端指令
  2. 前台服务保活
  3. 心跳机制
  4. 接收指令: 响铃/停止/状态查询/真关机/假关机
"""

import os
import sys
import json
import time
import threading
import traceback

# ============ 导入协议 ============
sys.path.insert(0, "/data/workspace/RemoteControlPhone")
from common.protocol import (
    CMD_RING, CMD_STOP_RING, CMD_STATUS, CMD_SHUTDOWN,
    CMD_HEARTBEAT, CMD_GET_INFO, CMD_FAKE_SHUTDOWN,
    CMD_WAKE_SCREEN, CMD_VIBRATE, CMD_SCREEN_ON, CMD_LOCK_SCREEN,
    DEFAULT_PORT, BUFFER_SIZE, HEARTBEAT_INTERVAL,
    send_message, recv_messages, create_response,
    RESP_OK, RESP_ERROR
)

# ============ Android 相关导入 ============
try:
    from jnius import autoclass, cast
    from android import activity
    from android.permissions import request_permissions, Permission

    PythonService = autoclass("org.kivy.android.PythonService")
    Context = autoclass("android.content.Context")
    Intent = autoclass("android.content.Intent")
    Notification = autoclass("android.app.Notification")
    NotificationBuilder = autoclass("android.app.Notification$Builder")
    NotificationChannel = autoclass("android.app.NotificationChannel")
    NotificationManager = autoclass("android.app.NotificationManager")
    PowerManager = autoclass("android.os.PowerManager")
    AudioManager = autoclass("android.media.AudioManager")
    MediaPlayer = autoclass("android.media.MediaPlayer")
    Vibrator = autoclass("android.os.Vibrator")
    KeyguardManager = autoclass("android.app.KeyguardManager")
    DevicePolicyManager = autoclass("android.app.admin.DevicePolicyManager")
    ComponentName = autoclass("android.content.ComponentName")
    Build = autoclass("android.os.Build")
    Log = autoclass("android.util.Log")
    ANDROID = True
except ImportError:
    ANDROID = False
    print("[!] 非Android环境，运行在模拟模式")


class RingtoneController:
    """铃声控制器 — 调用Android原生API播放铃声"""

    def __init__(self):
        self.media_player = None
        self.original_volume = 0
        self.is_playing = False

    def play_ringtone(self, volume_level="max"):
        """播放系统默认铃声（最大音量）"""
        if not ANDROID:
            print(f"[模拟] 播放铃声 (音量={volume_level})")
            self.is_playing = True
            return True

        try:
            context = PythonService.mService
            audio_manager = cast(AudioManager,
                                 context.getSystemService(Context.AUDIO_SERVICE))

            # 保存原始音量
            self.original_volume = audio_manager.getStreamVolume(
                AudioManager.STREAM_ALARM)
            max_vol = audio_manager.getStreamMaxVolume(
                AudioManager.STREAM_ALARM)

            # 设置最大音量
            audio_manager.setStreamVolume(
                AudioManager.STREAM_ALARM, max_vol, 0)
            # 同时设置铃声音量
            audio_manager.setStreamVolume(
                AudioManager.STREAM_RING,
                audio_manager.getStreamMaxVolume(AudioManager.STREAM_RING), 0)

            # 获取默认闹钟铃声URI并播放
            RingtoneManager = autoclass("android.media.RingtoneManager")
            uri = RingtoneManager.getDefaultUri(
                RingtoneManager.TYPE_ALARM)

            self.media_player = MediaPlayer()
            self.media_player.setDataSource(context, uri)
            self.media_player.setAudioStreamType(AudioManager.STREAM_ALARM)
            self.media_player.setLooping(True)
            self.media_player.prepare()
            self.media_player.start()
            self.is_playing = True

            Log.i("RemoteCtrl", "铃声播放中...")
            return True

        except Exception as e:
            Log.e("RemoteCtrl", f"播放铃声失败: {e}")
            traceback.print_exc()
            return False

    def stop_ringtone(self):
        """停止铃声并恢复音量"""
        if not ANDROID:
            print("[模拟] 停止铃声")
            self.is_playing = False
            return True

        try:
            if self.media_player and self.is_playing:
                self.media_player.stop()
                self.media_player.release()
                self.media_player = None

            # 恢复原始音量
            context = PythonService.mService
            audio_manager = cast(AudioManager,
                                 context.getSystemService(Context.AUDIO_SERVICE))
            audio_manager.setStreamVolume(
                AudioManager.STREAM_ALARM, self.original_volume, 0)

            self.is_playing = False
            Log.i("RemoteCtrl", "铃声已停止")
            return True

        except Exception as e:
            Log.e("RemoteCtrl", f"停止铃声失败: {e}")
            return False

    def vibrate(self, duration_ms=3000):
        """震动"""
        if not ANDROID:
            print(f"[模拟] 震动 {duration_ms}ms")
            return

        try:
            context = PythonService.mService
            vibrator = cast(Vibrator,
                            context.getSystemService(Context.VIBRATOR_SERVICE))
            if vibrator.hasVibrator():
                vibrator.vibrate(duration_ms)
        except Exception as e:
            Log.e("RemoteCtrl", f"震动失败: {e}")


class FakeShutdownController:
    """假关机控制器 — 显示黑屏覆盖层模拟关机"""

    def __init__(self):
        self.fake_off_active = False

    def activate_fake_shutdown(self):
        """激活假关机 — 黑屏+屏蔽按键"""
        if not ANDROID:
            print("[模拟] 假关机已激活 — 黑屏覆盖")
            self.fake_off_active = True
            return True

        try:
            # 启动假关机Activity（全屏黑色覆盖层）
            context = PythonService.mService
            intent = Intent(context, autoclass(
                "org.kivy.android.PythonActivity"))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            intent.putExtra("fake_shutdown", True)
            context.startActivity(intent)

            # 关闭屏幕但保持CPU运行
            power_manager = cast(PowerManager,
                                 context.getSystemService(Context.POWER_SERVICE))
            # 不真正熄屏，而是用黑色Activity覆盖
            self.fake_off_active = True

            Log.i("RemoteCtrl", "假关机模式已激活")
            return True

        except Exception as e:
            Log.e("RemoteCtrl", f"假关机失败: {e}")
            return False

    def deactivate_fake_shutdown(self):
        """关闭假关机"""
        self.fake_off_active = False
        if not ANDROID:
            print("[模拟] 假关机已关闭")
            return

        try:
            # 发送广播让假关机Activity自行关闭
            context = PythonService.mService
            intent = Intent("com.remotectrl.FAKE_SHUTDOWN_OFF")
            intent.setPackage(context.getPackageName())
            context.sendBroadcast(intent)
            Log.i("RemoteCtrl", "假关机模式已关闭")
        except Exception as e:
            Log.e("RemoteCtrl", f"关闭假关机失败: {e}")


class SocketServer:
    """Socket服务端 — 监听电脑端连接"""

    def __init__(self, port=DEFAULT_PORT):
        self.port = port
        self.server_socket = None
        self.client_socket = None
        self.running = False
        self.ringtone_ctrl = RingtoneController()
        self.fake_shutdown_ctrl = FakeShutdownController()
        self.lock = threading.Lock()

    def start(self):
        """启动服务端"""
        self.running = True
        server_thread = threading.Thread(target=self._run_server, daemon=True)
        server_thread.start()

        # 启动心跳广播线程
        heartbeat_thread = threading.Thread(
            target=self._broadcast_heartbeat, daemon=True)
        heartbeat_thread.start()

        print(f"[*] Socket服务端已启动，监听端口 {self.port}")

    def _run_server(self):
        """主服务循环"""
        import socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.settimeout(1.0)

        try:
            self.server_socket.bind(("0.0.0.0", self.port))
            self.server_socket.listen(5)
        except OSError as e:
            print(f"[!] 绑定端口失败: {e}")
            return

        while self.running:
            try:
                client_sock, addr = self.server_socket.accept()
                print(f"[+] 电脑端已连接: {addr}")

                with self.lock:
                    if self.client_socket:
                        try:
                            self.client_socket.close()
                        except:
                            pass
                    self.client_socket = client_sock

                # 为每个客户端启动处理线程
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_sock,), daemon=True)
                client_thread.start()

            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"[!] 服务端异常: {e}")
                break

    def _handle_client(self, client_sock):
        """处理单个客户端连接"""
        import socket
        client_sock.settimeout(60.0)

        while self.running:
            try:
                data = client_sock.recv(BUFFER_SIZE)
                if not data:
                    print("[!] 客户端断开连接")
                    break

                # 解析消息
                try:
                    text = data.decode("utf-8").strip()
                    messages = []
                    for line in text.split("\n"):
                        line = line.strip()
                        if line:
                            messages.append(json.loads(line))
                except json.JSONDecodeError:
                    print(f"[!] 收到无效消息: {data}")
                    continue

                for msg in messages:
                    self._process_command(client_sock, msg)

            except socket.timeout:
                continue
            except ConnectionResetError:
                print("[!] 连接被重置")
                break
            except Exception as e:
                print(f"[!] 客户端处理异常: {e}")
                break

        # 清理
        try:
            client_sock.close()
        except:
            pass
        with self.lock:
            if self.client_socket == client_sock:
                self.client_socket = None

    def _process_command(self, client_sock, msg):
        """处理单条指令"""
        cmd = msg.get("cmd", "")
        data = msg.get("data", {})

        print(f"[*] 收到指令: {cmd}")

        response = {"status": RESP_OK, "message": "执行成功"}

        if cmd == CMD_RING:
            # 播放铃声
            result = self.ringtone_ctrl.play_ringtone()
            if not result:
                response["status"] = RESP_ERROR
                response["message"] = "铃声播放失败"

        elif cmd == CMD_STOP_RING:
            # 停止铃声
            self.ringtone_ctrl.stop_ringtone()

        elif cmd == CMD_VIBRATE:
            # 震动
            duration = data.get("duration", 3000)
            self.ringtone_ctrl.vibrate(duration)

        elif cmd == CMD_FAKE_SHUTDOWN:
            # 假关机
            result = self.fake_shutdown_ctrl.activate_fake_shutdown()
            if not result:
                response["status"] = RESP_ERROR
                response["message"] = "假关机失败"

        elif cmd == CMD_WAKE_SCREEN:
            # 唤醒屏幕
            self.fake_shutdown_ctrl.deactivate_fake_shutdown()
            self._wake_screen()

        elif cmd == CMD_SHUTDOWN:
            # 真关机
            response["message"] = "正在关机..."
            self._send_response(client_sock, response)
            self._real_shutdown()
            return

        elif cmd == CMD_STATUS:
            # 返回状态
            response["data"] = self._get_status()

        elif cmd == CMD_GET_INFO:
            # 返回设备信息
            response["data"] = self._get_device_info()

        elif cmd == CMD_HEARTBEAT:
            # 心跳回应
            response["status"] = "PONG"
            response["message"] = "alive"

        else:
            response["status"] = RESP_ERROR
            response["message"] = f"未知指令: {cmd}"

        self._send_response(client_sock, response)

    def _send_response(self, client_sock, response):
        """发送响应"""
        try:
            import socket
            msg_json = json.dumps(response, ensure_ascii=False) + "\n"
            client_sock.sendall(msg_json.encode("utf-8"))
        except (socket.error, BrokenPipeError):
            pass

    def _get_status(self):
        """获取当前状态"""
        status = {
            "online": True,
            "ringtone_playing": self.ringtone_ctrl.is_playing,
            "fake_shutdown": self.fake_shutdown_ctrl.fake_off_active,
            "timestamp": int(time.time()),
        }
        if ANDROID:
            try:
                status["battery"] = self._get_battery_level()
                status["screen_on"] = self._is_screen_on()
            except:
                pass
        return status

    def _get_device_info(self):
        """获取设备信息"""
        info = {
            "app_name": "Android System Service",
            "version": "1.0.0",
            "protocol": "1.0.0",
        }
        if ANDROID:
            info["device_model"] = Build.MODEL
            info["android_version"] = Build.VERSION.RELEASE
            info["sdk_int"] = Build.VERSION.SDK_INT
        return info

    def _wake_screen(self):
        """唤醒屏幕"""
        if not ANDROID:
            return
        try:
            context = PythonService.mService
            power_manager = cast(PowerManager,
                                 context.getSystemService(Context.POWER_SERVICE))
            wl = power_manager.newWakeLock(
                PowerManager.FULL_WAKE_LOCK |
                PowerManager.ACQUIRE_CAUSES_WAKEUP |
                PowerManager.ON_AFTER_RELEASE,
                "RemoteCtrl::WakeLock"
            )
            wl.acquire(5000)  # 唤醒5秒后释放
        except Exception as e:
            Log.e("RemoteCtrl", f"唤醒屏幕失败: {e}")

    def _real_shutdown(self):
        """真正关机"""
        print("[*] 执行真正关机...")
        if not ANDROID:
            print("[模拟] 设备已关机")
            return

        try:
            # 方式1: 通过Intent关机（需要系统权限）
            context = PythonService.mService
            intent = Intent("android.intent.action.ACTION_REQUEST_SHUTDOWN")
            intent.putExtra("android.intent.extra.KEY_CONFIRM", False)
            intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
        except Exception as e:
            Log.e("RemoteCtrl", f"关机失败: {e}")
            # 备选方案: 执行reboot命令
            try:
                os.system("su -c 'reboot -p'")
            except:
                pass

    def _get_battery_level(self):
        """获取电量"""
        try:
            context = PythonService.mService
            battery_intent = context.registerReceiver(
                None, autoclass("android.content.IntentFilter")(
                    "android.intent.action.BATTERY_CHANGED"))
            level = battery_intent.getIntExtra("level", -1)
            scale = battery_intent.getIntExtra("scale", -1)
            if scale > 0:
                return int(level * 100 / scale)
            return -1
        except:
            return -1

    def _is_screen_on(self):
        """检测屏幕是否亮着"""
        try:
            context = PythonService.mService
            power_manager = cast(PowerManager,
                                 context.getSystemService(Context.POWER_SERVICE))
            return power_manager.isInteractive()
        except:
            return True

    def _broadcast_heartbeat(self):
        """定期发送心跳（如果客户端在线）"""
        import socket
        while self.running:
            time.sleep(HEARTBEAT_INTERVAL)
            with self.lock:
                if self.client_socket:
                    try:
                        hb = json.dumps({
                            "cmd": "HEARTBEAT",
                            "data": self._get_status(),
                            "timestamp": int(time.time())
                        }, ensure_ascii=False) + "\n"
                        self.client_socket.sendall(hb.encode("utf-8"))
                    except socket.error:
                        self.client_socket = None

    def stop(self):
        """停止服务"""
        self.running = False
        self.ringtone_ctrl.stop_ringtone()
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass


# ============ 前台服务通知 ============
def create_foreground_notification():
    """创建前台服务通知（伪装成系统服务通知）"""
    if not ANDROID:
        return None

    try:
        context = PythonService.mService
        nm = cast(NotificationManager,
                  context.getSystemService(Context.NOTIFICATION_SERVICE))

        # Android 8.0+ 需要通知渠道
        if Build.VERSION.SDK_INT >= 26:
            channel_id = "system_service_channel"
            channel = NotificationChannel(
                channel_id,
                "System Service",  # 伪装名称
                NotificationManager.IMPORTANCE_MIN  # 最低优先级，不打扰用户
            )
            channel.setDescription("Android System Background Service")
            channel.setShowBadge(False)
            nm.createNotificationChannel(channel)
        else:
            channel_id = ""

        # 使用系统图标
        icon = context.getApplicationInfo().icon
        if icon == 0:
            icon = context.getResources().getIdentifier(
                "android:drawable/sym_def_app_icon", None, None)

        builder = NotificationBuilder(context, channel_id)
        builder.setContentTitle("Android System")
        builder.setContentText("System services running")
        builder.setSmallIcon(icon)
        builder.setOngoing(True)  # 不可清除
        builder.setPriority(Notification.PRIORITY_MIN)
        builder.setCategory(Notification.CATEGORY_SYSTEM)

        return builder.build()
    except Exception as e:
        Log.e("RemoteCtrl", f"创建通知失败: {e}")
        return None


def main():
    """服务入口"""
    print("=" * 50)
    print("  Android System Service v1.0.0")
    print("  Remote Control Module")
    print("=" * 50)

    # 请求必要权限
    if ANDROID:
        request_permissions([
            Permission.RECORD_AUDIO,
            Permission.VIBRATE,
            Permission.WAKE_LOCK,
            Permission.FOREGROUND_SERVICE,
        ])

        # 启动前台服务（伪装）
        notification = create_foreground_notification()
        if notification:
            PythonService.mService.startForeground(1, notification)
            print("[*] 前台服务已启动 (伪装: Android System)")

    # 启动Socket服务端
    server = SocketServer(port=DEFAULT_PORT)
    server.start()

    # 主线程保持运行
    try:
        while True:
            time.sleep(10)
            # 定期打印状态
            if ANDROID:
                Log.i("RemoteCtrl", "Service running...")
    except KeyboardInterrupt:
        print("\n[*] 正在停止服务...")
        server.stop()
        if ANDROID:
            PythonService.mService.stopForeground(True)
        sys.exit(0)


if __name__ == "__main__":
    main()
