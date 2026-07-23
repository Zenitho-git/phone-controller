"""
电脑端打包脚本 — 将电脑端程序打包成 Windows .exe
使用 PyInstaller，在 Windows + PyCharm 环境下运行

使用方式 (在 PyCharm 的 Terminal 中执行):
    pip install pyinstaller
    python build_exe.py

生成的 exe 在 dist/ 目录下，双击即可运行，无需安装 Python
"""

import os
import sys
import shutil
import subprocess

# 确保在正确目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC_CLIENT_DIR = os.path.join(PROJECT_ROOT, "pc_client")
DIST_DIR = os.path.join(PROJECT_ROOT, "dist_exe")

sys.path.insert(0, PROJECT_ROOT)


def print_color(msg, color="cyan"):
    """彩色输出"""
    colors = {
        "red": "\033[91m", "green": "\033[92m", "yellow": "\033[93m",
        "blue": "\033[94m", "magenta": "\033[95m", "cyan": "\033[96m",
        "reset": "\033[0m", "bold": "\033[1m"
    }
    c = colors.get(color, colors["cyan"])
    print(f"{c}{msg}{colors['reset']}")


def check_environment():
    """检查环境"""
    print_color("=" * 55, "bold")
    print_color("  🖥️  电脑端程序打包工具 (Windows)", "bold")
    print_color("=" * 55, "reset")

    # 检查 PyInstaller
    try:
        import PyInstaller
        print_color(f"  ✓ PyInstaller: {PyInstaller.__version__}", "green")
    except ImportError:
        print_color("  ✗ PyInstaller 未安装", "red")
        print_color("    请执行: pip install pyinstaller", "yellow")
        return False

    # 检查 Kivy
    try:
        import kivy
        print_color(f"  ✓ Kivy: {kivy.__version__}", "green")
    except ImportError:
        print_color("  ✗ Kivy 未安装", "red")
        print_color("    请执行: pip install kivy", "yellow")
        return False

    # 检查 Python 版本
    print_color(f"  ✓ Python: {sys.version.split()[0]}", "green")

    # 检查源码文件
    required_files = [
        os.path.join(PC_CLIENT_DIR, "main.py"),
        os.path.join(PC_CLIENT_DIR, "client.py"),
        os.path.join(PROJECT_ROOT, "common", "protocol.py"),
    ]
    for f in required_files:
        if os.path.exists(f):
            print_color(f"  ✓ {os.path.relpath(f, PROJECT_ROOT)}", "green")
        else:
            print_color(f"  ✗ 缺少: {os.path.relpath(f, PROJECT_ROOT)}", "red")
            return False

    return True


def build_gui_exe():
    """打包 GUI 版本 (.exe)"""
    print_color("\n📦 打包 GUI 图形界面版本...", "cyan")

    # 清理旧构建
    for d in ["build", "dist"]:
        dpath = os.path.join(PC_CLIENT_DIR, d)
        if os.path.exists(dpath):
            shutil.rmtree(dpath)
            print_color(f"  清理: {d}", "yellow")

    # PyInstaller 命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=PhoneController",       # exe 名称
        "--windowed",                   # 无控制台窗口
        "--onefile",                    # 单文件
        "--noconfirm",                  # 不确认覆盖
        # 图标 (如果有)
        # "--icon=assets/icon.ico",
        # 隐藏导入
        "--hidden-import=kivy",
        "--hidden-import=kivy.app",
        "--hidden-import=kivy.uix.boxlayout",
        "--hidden-import=kivy.uix.button",
        "--hidden-import=kivy.uix.label",
        "--hidden-import=kivy.uix.textinput",
        "--hidden-import=kivy.uix.popup",
        "--hidden-import=kivy.uix.progressbar",
        "--hidden-import=kivy.clock",
        "--hidden-import=kivy.core.window",
        "--hidden-import=kivy.graphics",
        "--hidden-import=kivy.uix.scrollview",
        "--hidden-import=kivy.uix.gridlayout",
        # 包含 common 模块
        "--paths", PROJECT_ROOT,
        # 排除不需要的大模块
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=scipy",
        "--exclude-module=pandas",
        "--exclude-module=tkinter",
        os.path.join(PC_CLIENT_DIR, "main.py"),
    ]

    print_color(f"  执行: pyinstaller --name=PhoneController ...", "blue")
    result = subprocess.run(cmd, cwd=PC_CLIENT_DIR)

    if result.returncode == 0:
        exe_path = os.path.join(PC_CLIENT_DIR, "dist", "PhoneController.exe")
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print_color(f"  ✓ GUI版打包成功!", "green")
            print_color(f"    路径: {exe_path}", "green")
            print_color(f"    大小: {size_mb:.1f} MB", "green")
            return exe_path

    print_color("  ✗ GUI版打包失败!", "red")
    return None


def build_console_exe():
    """打包命令行版本 (.exe)"""
    print_color("\n📦 打包命令行控制台版本...", "cyan")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=PhoneRinger",          # exe 名称
        "--onefile",                    # 单文件
        "--noconfirm",
        "--paths", PROJECT_ROOT,
        "--hidden-import=kivy",
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=scipy",
        "--exclude-module=pandas",
        "--exclude-module=tkinter",
        os.path.join(PC_CLIENT_DIR, "console_main.py"),
    ]

    result = subprocess.run(cmd, cwd=PC_CLIENT_DIR)

    if result.returncode == 0:
        exe_path = os.path.join(PC_CLIENT_DIR, "dist", "PhoneRinger.exe")
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print_color(f"  ✓ 命令行版打包成功!", "green")
            print_color(f"    路径: {exe_path}", "green")
            print_color(f"    大小: {size_mb:.1f} MB", "green")
            return exe_path

    print_color("  ✗ 命令行版打包失败!", "red")
    return None


def build_quick_start_exe():
    """打包一键响铃版本 (.exe) — 最简单"""
    print_color("\n📦 打包一键响铃版本...", "cyan")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=FindMyPhone",         # exe 名称 (更直观)
        "--onefile",
        "--noconfirm",
        "--paths", PROJECT_ROOT,
        "--hidden-import=kivy",
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=scipy",
        "--exclude-module=pandas",
        "--exclude-module=tkinter",
        os.path.join(PROJECT_ROOT, "quick_start.py"),
    ]

    result = subprocess.run(cmd, cwd=PROJECT_ROOT)

    if result.returncode == 0:
        # exe 在 quick_start 的 dist 目录
        exe_path = os.path.join(PROJECT_ROOT, "dist", "FindMyPhone.exe")
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print_color(f"  ✓ 一键响铃版打包成功!", "green")
            print_color(f"    路径: {exe_path}", "green")
            print_color(f"    大小: {size_mb:.1f} MB", "green")
            return exe_path

    print_color("  ✗ 一键响铃版打包失败!", "red")
    return None


def create_release_package(gui_exe, console_exe, quick_exe):
    """创建发布包"""
    print_color("\n📁 创建发布包...", "cyan")

    os.makedirs(DIST_DIR, exist_ok=True)

    # 复制 exe 文件
    exes = {
        "PhoneController.exe": gui_exe,
        "PhoneRinger.exe": console_exe,
        "FindMyPhone.exe": quick_exe,
    }

    for name, path in exes.items():
        if path and os.path.exists(path):
            dst = os.path.join(DIST_DIR, name)
            shutil.copy2(path, dst)
            size_mb = os.path.getsize(dst) / (1024 * 1024)
            print_color(f"  ✓ {name} ({size_mb:.1f} MB)", "green")

    # 创建说明文件
    readme_path = os.path.join(DIST_DIR, "使用说明.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("""=====================================================
   手机远程响铃控制 — 电脑端程序 (Windows)
=====================================================

📦 包含三个程序:

  1. FindMyPhone.exe     ← 🔥 最简单！双击就响铃
  2. PhoneController.exe  ← 🎨 图形界面控制面板
  3. PhoneRinger.exe      ← ⌨️  命令行控制台

=====================================================
使用方法:
=====================================================

【方式1: 一键响铃 (推荐)】
  双击 FindMyPhone.exe
  → 自动扫描局域网
  → 选择你的手机
  → 手机立刻最大音量响铃
  → 找到手机后按回车停止

【方式2: 图形界面】
  双击 PhoneController.exe
  → 输入手机IP地址
  → 点击「连接」
  → 选择各种控制按钮

【方式3: 命令行】
  双击 PhoneRinger.exe
  或右键 → 以管理员身份运行

=====================================================
前提条件:
=====================================================

  ✓ 手机和电脑连同一个WiFi
  ✓ 手机已安装 APK 并运行
  ✓ 防火墙放行端口 9527 (或允许程序通过)

=====================================================
故障排查:
=====================================================

  Q: 连不上手机?
  A: 1. ping 手机IP 看是否通
     2. 检查手机APK是否在运行
     3. 关闭电脑防火墙试试

  Q: 杀毒软件报毒?
  A: 这是自己编译的程序，可以添加白名单

=====================================================
版本: v1.0.0
仅限个人合法使用 (找回自己手机)
=====================================================
""")
    print_color(f"  ✓ 使用说明.txt", "green")

    # 创建启动批处理脚本
    bat_path = os.path.join(DIST_DIR, "启动_一键响铃.bat")
    with open(bat_path, "w") as f:
        f.write('@echo off\n')
        f.write('title 手机响铃遥控器\n')
        f.write('color 0A\n')
        f.write('echo.\n')
        f.write('echo  ========================================\n')
        f.write('echo    正在启动手机响铃遥控器...\n')
        f.write('echo  ========================================\n')
        f.write('echo.\n')
        f.write('start "" "%~dp0FindMyPhone.exe"\n')
        f.write('exit\n')
    print_color(f"  ✓ 启动_一键响铃.bat", "green")

    bat2_path = os.path.join(DIST_DIR, "启动_控制面板.bat")
    with open(bat2_path, "w") as f:
        f.write('@echo off\n')
        f.write('title 手机远程控制面板\n')
        f.write('color 0B\n')
        f.write('echo.\n')
        f.write('echo  ========================================\n')
        f.write('echo    正在启动控制面板...\n')
        f.write('echo  ========================================\n')
        f.write('echo.\n')
        f.write('start "" "%~dp0PhoneController.exe"\n')
        f.write('exit\n')
    print_color(f"  ✓ 启动_控制面板.bat", "green")

    # 显示结果
    print_color(f"\n{'='*55}", "bold")
    print_color(f"  🎉 发布包已生成!", "green")
    print_color(f"  目录: {DIST_DIR}", "bold")
    print_color(f"{'='*55}", "bold")

    files = os.listdir(DIST_DIR)
    total_size = 0
    for f in sorted(files):
        fp = os.path.join(DIST_DIR, f)
        size = os.path.getsize(fp)
        total_size += size
        print(f"  📄 {f:30s} {size/1024/1024:>6.1f} MB")

    print_color(f"\n  总计: {len(files)} 个文件, {total_size/1024/1024:.1f} MB", "cyan")


def main():
    """主函数"""
    # 切换工作目录到项目根
    os.chdir(PROJECT_ROOT)

    # 检查环境
    if not check_environment():
        print_color("\n⚠️ 环境检查未通过，请先安装依赖", "red")
        print_color("  在 PyCharm Terminal 中执行:", "yellow")
        print_color("  pip install pyinstaller kivy", "yellow")
        input("\n按回车退出...")
        sys.exit(1)

    # 选择打包目标
    print_color("\n请选择打包版本:", "bold")
    print("  1) 🔥 一键响铃版 (FindMyPhone.exe) — 最简单")
    print("  2) 🎨 图形界面版 (PhoneController.exe) — 功能最全")
    print("  3) ⌨️  命令行版 (PhoneRinger.exe) — 轻量")
    print("  4) 📦 全部打包 (推荐)")
    print("  5) 仅检查环境")

    choice = input("\n选择 [4]: ").strip() or "4"

    results = {}

    if choice in ("1", "4"):
        results["quick"] = build_quick_start_exe()

    if choice in ("2", "4"):
        results["gui"] = build_gui_exe()

    if choice in ("3", "4"):
        results["console"] = build_console_exe()

    if choice == "5":
        print_color("\n环境检查完成 ✓", "green")
        return

    # 创建发布包
    if any(results.values()):
        create_release_package(
            results.get("gui"),
            results.get("console"),
            results.get("quick")
        )

        print_color("\n✅ 全部完成!", "green")
        print_color(f"\n下一步:", "bold")
        print("  1. 打开 dist_exe/ 文件夹")
        print("  2. 双击 .bat 文件即可运行")
        print("  3. 也可以直接双击 .exe 运行")
        print("  4. 把 dist_exe/ 文件夹复制到任何电脑都能用")

    input("\n按回车退出...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_color("\n\n已取消", "yellow")
        sys.exit(0)
