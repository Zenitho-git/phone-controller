"""
应用配置文件 — 集中管理所有可调参数
"""

# ============ 网络配置 ============
NETWORK = {
    "port": 9527,                  # Socket监听端口
    "host": "0.0.0.0",             # 监听地址
    "buffer_size": 4096,           # 接收缓冲区
    "socket_timeout": 30,          # Socket超时(秒)
    "heartbeat_interval": 15,      # 心跳间隔(秒)
    "reconnect_delay": 3,          # 重连延迟(秒)
    "max_reconnect_attempts": 0,   # 最大重连次数(0=无限)
}

# ============ 假关机配置 ============
FAKE_SHUTDOWN = {
    "combo_key": "VOL_DOWN+POWER",  # 真关机组合键
    "hold_duration": 5.0,           # 需要按住秒数
    "show_shutdown_anim": True,     # 显示关机动画
    "play_shutdown_sound": False,   # 播放关机音效
    "dim_screen": True,             # 调暗屏幕(省电)
    "allow_wake_by_notification": True,  # 通知可唤醒
}

# ============ 铃声配置 ============
RINGTONE = {
    "default_volume": "max",        # 默认音量: max/medium/low
    "ringtone_type": "alarm",      # 铃声类型: alarm/ring/notification
    "loop_play": True,             # 循环播放
    "max_duration": 300,           # 最大播放时长(秒) 0=不限制
    "fade_in": True,               # 渐入效果
    "override_silent": True,       # 静音模式下也响
}

# ============ 保活配置 ============
KEEP_ALIVE = {
    "foreground_service": True,     # 前台服务
    "wake_lock": True,              # 保持CPU运行
    "wifi_lock": True,              # 保持WiFi连接
    "notification_priority": "min", # 通知优先级: min/low/default
    "notification_title": "Android System",  # 伪装通知标题
    "notification_text": "System services running",
    "use_job_scheduler": True,      # 使用JobScheduler复活
    "use_alarm_manager": True,      # 使用AlarmManager定时唤醒
}

# ============ 伪装配置 ============
DISGUISE = {
    "app_name": "Android System",           # 应用显示名
    "app_label": "Android System Service",  # 设置中显示名
    "icon_resource": "@android:drawable/sym_def_app_icon",  # 系统图标
    "hide_from_settings": False,           # 是否在设置中隐藏
    "fake_package_name": "com.android.system.svc",  # 伪装包名
    "use_system_uid": False,               # 是否使用系统UID(需root)
}

# ============ 安全配置 ============
SECURITY = {
    "require_auth": False,         # 是否需要认证
    "auth_password": "",           # 认证密码(空=不需要)
    "allowed_ips": [],             # 允许连接的IP(空=全部)
    "max_failed_attempts": 5,     # 最大失败次数
    "lockout_duration": 300,       # 锁定时长(秒)
    "encrypt_traffic": False,      # 是否加密通信
}

# ============ 日志配置 ============
LOGGING = {
    "enabled": True,
    "level": "INFO",              # DEBUG/INFO/WARNING/ERROR
    "file_log": False,             # 是否写文件
    "log_file": "/sdcard/Android/system_log.txt",
    "max_log_size": 1024 * 100,   # 最大日志大小(100KB)
    "log_to_android": True,        # 输出到Android Logcat
}

# ============ 版本信息 ============
VERSION = {
    "name": "Android System Service",
    "version": "1.0.0",
    "protocol": "1.0.0",
    "build": 100,
    "min_android": 21,  # Android 5.0
    "target_android": 31,  # Android 12
}

# ============ 兼容性 ============
COMPATIBILITY = {
    # 厂商特定适配
    "xiaomi_whitelist": True,      # 小米自启动白名单
    "huawei_whitelist": True,      # 华为自启动白名单
    "oppo_whitelist": True,        # OPPO自启动白名单
    "vivo_whitelist": True,        # vivo自启动白名单
    "samsung_dex_mode": False,     # 三星Dex模式
    "oneplus_aggressive_doze": True,  # 一加深度Doze适配
}


def get_config():
    """获取完整配置字典"""
    return {
        "network": NETWORK,
        "fake_shutdown": FAKE_SHUTDOWN,
        "ringtone": RINGTONE,
        "keep_alive": KEEP_ALIVE,
        "disguise": DISGUISE,
        "security": SECURITY,
        "logging": LOGGING,
        "version": VERSION,
        "compatibility": COMPATIBILITY,
    }


def print_config():
    """打印当前配置"""
    import json
    config = get_config()
    print(json.dumps(config, indent=2, ensure_ascii=False))
