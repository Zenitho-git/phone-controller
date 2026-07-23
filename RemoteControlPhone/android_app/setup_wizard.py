"""
安装后设置向导 — 引导用户完成必要配置
在手机端首次运行时执行，确保所有权限和设置正确
"""

import sys

try:
    from jnius import autoclass, cast
    from android import android_activity
    from android.permissions import request_permissions, Permission, check_permission
    Context = autoclass("android.content.Context")
    Intent = autoclass("android.content.Intent")
    Settings = autoclass("android.provider.Settings")
    PowerManager = autoclass("android.os.PowerManager")
    Log = autoclass("android.util.Log")
    ANDROID = True
except ImportError:
    ANDROID = False

# ============ 设置步骤 ============

def step_1_grant_permissions():
    """步骤1: 请求所有必要权限"""
    print("\n" + "=" * 50)
    print("  📋 步骤 1/6: 请求权限")
    print("=" * 50)

    if not ANDROID:
        print("  [模拟] 请求权限...")
        return True

    permissions = [
        Permission.INTERNET,
        Permission.WAKE_LOCK,
        Permission.VIBRATE,
        Permission.FOREGROUND_SERVICE,
        Permission.RECEIVE_BOOT_COMPLETED,
        Permission.READ_PHONE_STATE,
        Permission.ACCESS_NETWORK_STATE,
        Permission.MODIFY_AUDIO_SETTINGS,
        Permission.SYSTEM_ALERT_WINDOW,
        Permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,
    ]

    try:
        request_permissions(permissions)
        print("  [✓] 权限请求已发送")
        print("  ⚠️ 请在弹出的对话框中全部点击「允许」")
        return True
    except Exception as e:
        print(f"  [✗] 权限请求失败: {e}")
        return False


def step_2_disable_battery_optimization():
    """步骤2: 关闭电池优化"""
    print("\n" + "=" * 50)
    print("  🔋 步骤 2/6: 关闭电池优化")
    print("=" * 50)

    if not ANDROID:
        print("  [模拟] 关闭电池优化...")
        return True

    try:
        context = android_activity.getApplicationContext()
        package_name = context.getPackageName()

        # 检查是否已被优化
        pm = cast(PowerManager, context.getSystemService(Context.POWER_SERVICE))
        if pm.isIgnoringBatteryOptimizations(package_name):
            print("  [✓] 电池优化已关闭")
            return True

        # 引导用户关闭
        print("  ⚠️ 需要手动关闭电池优化:")
        print("     设置 → 电池 → 电池优化 → 找到本应用 → 不允许")
        print("")
        print("  或在开发者选项中搜索 '电池优化' 进行设置")

        # 尝试直接打开设置页面
        try:
            intent = Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
            print("  [→] 已打开电池优化设置页面")
        except Exception:
            pass

        return True
    except Exception as e:
        print(f"  [!] {e}")
        return False


def step_3_auto_start():
    """步骤3: 设置自启动"""
    print("\n" + "=" * 50)
    print("  🔄 步骤 3/6: 设置自启动")
    print("=" * 50)

    print("  ⚠️ 不同品牌手机设置路径不同:")
    print("")
    print("  ┌─────────────────────────────────────────┐")
    print("  │ 华为/荣耀: 手机管家→自启管理→允许本应用  │")
    print("  │ 小米/红米: 安全中心→授权管理→自启动→允许 │")
    print("  │ OPPO/vivo: 设置→电池→自启动→允许        │")
    print("  │ 三星: 设置→电池→不受监视的应用→添加      │")
    print("  │ 一加: 设置→电池→优化→不优化             │")
    print("  │ 通用: 设置→应用→本应用→电池→不限制      │")
    print("  └─────────────────────────────────────────┘")
    print("")
    print("  提示: 搜索『后台运行』或『自启动』即可找到")

    if ANDROID:
        try:
            # 尝试打开自启动设置
            context = android_activity.getApplicationContext()
            intent = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
            intent.setData(autoclass("android.net.Uri").parse(
                f"package:{context.getPackageName()}"))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
            print("  [→] 已打开应用设置页面")
        except Exception:
            pass

    return True


def step_4_lock_background():
    """步骤4: 锁定后台"""
    print("\n" + "=" * 50)
    print("  🔒 步骤 4/6: 锁定后台进程")
    print("=" * 50)

    print("  ⚠️ 防止被系统清理的重要步骤:")
    print("")
    print("  1. 打开最近任务(多任务)视图")
    print("  2. 下拉本应用卡片 → 锁定 🔒")
    print("  3. 或在应用信息中开启『锁定后台』")
    print("")
    print("  这样即使清理内存也不会被杀掉")


def step_5_hide_icon():
    """步骤5: 隐藏图标"""
    print("\n" + "=" * 50)
    print("  👻 步骤 5/6: 隐藏桌面图标")
    print("=" * 50)

    if not ANDROID:
        print("  [模拟] 隐藏图标...")
        return True

    try:
        context = android_activity.getApplicationContext()
        pm = context.getPackageManager()
        package_name = context.getPackageName()

        # 隐藏所有启动Activity
        activities = [
            "org.kivy.android.PythonActivity",
            f"{package_name}.MainActivity",
            f"{package_name}.ui.MainActivity",
        ]

        for act in activities:
            try:
                component = autoclass("android.content.ComponentName")(
                    context, act)
                pm.setComponentEnabledSetting(
                    component,
                    autoclass("android.content.pm.PackageManager")
                    .COMPONENT_ENABLED_STATE_DISABLED,
                    autoclass("android.content.pm.PackageManager")
                    .DONT_KILL_APP
                )
            except Exception:
                continue

        print("  [✓] 桌面图标已隐藏")
        print("  [i] 应用仍在后台运行，功能不受影响")
        print("  [i] 如需恢复图标，运行: adb shell cmd package list packages")
        return True

    except Exception as e:
        print(f"  [!] {e}")
        return False


def step_6_start_service():
    """步骤6: 启动后台服务"""
    print("\n" + "=" * 50)
    print("  🚀 步骤 6/6: 启动后台服务")
    print("=" * 50)

    if not ANDROID:
        print("  [模拟] 启动后台服务...")
        print("  [✓] 模拟完成 — 所有步骤就绪")
        return True

    try:
        context = android_activity.getApplicationContext()

        # 启动前台服务
        service_intent = Intent(context,
                                autoclass("org.kivy.android.PythonService"))
        service_intent.setAction("service_start")
        service_intent.putExtra("service_class", "service.main:main")

        if hasattr(context, "startForegroundService"):
            context.startForegroundService(service_intent)
        else:
            context.startService(service_intent)

        print("  [✓] 后台服务已启动")
        print("  [✓] Socket监听端口: 9527")
        print("")
        print("  🎉 所有设置完成！手机已进入监控状态")
        print("  💡 电脑端连接此手机IP即可远程控制")
        return True

    except Exception as e:
        print(f"  [✗] 启动服务失败: {e}")
        return False


def run_all_steps():
    """执行所有设置步骤"""
    print("""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║     📱 Android System Service — 安装向导             ║
║                                                      ║
║     本向导将引导您完成所有必要设置                    ║
║     确保应用在后台稳定运行                           ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
    """)

    steps = [
        ("权限请求", step_1_grant_permissions),
        ("电池优化", step_2_disable_battery_optimization),
        ("自启动设置", step_3_auto_start),
        ("后台锁定", step_4_lock_background),
        ("隐藏图标", step_5_hide_icon),
        ("启动服务", step_6_start_service),
    ]

    results = []
    for name, func in steps:
        try:
            ok = func()
            results.append((name, ok))
        except Exception as e:
            results.append((name, False))
            print(f"  [✗] {name} 步骤异常: {e}")

        # 等待用户确认
        if name != "启动服务":
            input(f"\n  {chr(168)} 按回车继续下一步...")

    # 总结
    print("\n" + "=" * 50)
    print("  📊 设置结果汇总")
    print("=" * 50)
    for name, ok in results:
        status = f"{chr(10003)}" if ok else f"{chr(10007)}"
        color = "\033[92m" if ok else "\033[91m"
        print(f"  {color}{status}\033[0m {name}")

    print(f"\n  {'🎉 全部完成!' if all(r[1] for r in results) else '⚠️ 部分步骤未完成'}")
    print("")
    print("  下一步: 在电脑端运行 pc_client/console_main.py")
    print("  然后输入本手机的IP地址即可连接")


if __name__ == "__main__":
    run_all_steps()
