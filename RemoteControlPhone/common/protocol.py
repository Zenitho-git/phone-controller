"""
通信协议定义 — 电脑端与手机端共享
消息格式: JSON over TCP Socket
"""

import json
import time
import socket

# ============ 指令常量 ============
CMD_RING = "RING"               # 让手机响铃
CMD_STOP_RING = "STOP_RING"     # 停止响铃
CMD_STATUS = "STATUS"           # 查询手机状态
CMD_SHUTDOWN = "SHUTDOWN"       # 真关机
CMD_HEARTBEAT = "HEARTBEAT"     # 心跳包
CMD_PING = "PING"               # 心跳包
CMD_GET_INFO = "GET_INFO"       # 获取设备信息
CMD_FAKE_SHUTDOWN = "FAKE_OFF"  # 触发假关机
CMD_WAKE_SCREEN = "WAKE"        # 唤醒屏幕
CMD_VIBRATE = "VIBRATE"         # 震动
CMD_SCREEN_ON = "SCREEN_ON"     # 点亮屏幕
CMD_LOCK_SCREEN = "LOCK"        # 锁屏

# ============ 默认配置 ============
DEFAULT_PORT = 9527             # 默认通信端口
DEFAULT_HOST = "0.0.0.0"        # 默认监听地址
BUFFER_SIZE = 4096              # 接收缓冲区
HEARTBEAT_INTERVAL = 15         # 心跳间隔(秒)
RECONNECT_DELAY = 3             # 重连延迟(秒)
SOCKET_TIMEOUT = 30             # Socket超时(秒)

# ============ 协议版本 ============
PROTOCOL_VERSION = "1.0.0"


def create_message(cmd, data=None):
    """创建标准协议消息"""
    msg = {
        "version": PROTOCOL_VERSION,
        "cmd": cmd,
        "data": data if data is not None else {},
        "timestamp": int(time.time()),
    }
    return json.dumps(msg, ensure_ascii=False)


def parse_message(raw_bytes):
    """解析接收到的消息"""
    try:
        text = raw_bytes.decode("utf-8").strip()
        # 支持多消息粘包，按换行分割
        messages = []
        for line in text.split("\n"):
            line = line.strip()
            if line:
                messages.append(json.loads(line))
        return messages
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise ValueError(f"协议解析失败: {e}")


def send_message(sock, cmd, data=None):
    """通过Socket发送消息（自动加换行分隔符）"""
    msg = create_message(cmd, data) + "\n"
    sock.sendall(msg.encode("utf-8"))


def recv_messages(sock, timeout=5):
    """从Socket接收消息，支持超时"""
    sock.settimeout(timeout)
    try:
        data = sock.recv(BUFFER_SIZE)
        if not data:
            return None  # 连接关闭
        return parse_message(data)
    except socket.timeout:
        return []
    except ConnectionResetError:
        return None


# ============ 响应状态码 ============
RESP_OK = "OK"
RESP_ERROR = "ERROR"
RESP_BUSY = "BUSY"

def create_response(status, message="", extra=None):
    """创建响应消息"""
    resp = {
        "version": PROTOCOL_VERSION,
        "status": status,
        "message": message,
        "timestamp": int(time.time()),
    }
    if extra:
        resp["data"] = extra
    return json.dumps(resp, ensure_ascii=False) + "\n"
