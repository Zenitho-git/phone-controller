#!/usr/bin/env python3
"""
APK 自动打包脚本
功能:
  1. 检查打包环境
  2. 复制源文件到打包目录
  3. 调用 buildozer 打包
  4. 输出APK路径

使用方式:
  python build_apk.py

前置条件:
  - 安装 buildozer: pip install buildozer
  - 安装 Android SDK + NDK
  - Linux 环境 (Ubuntu推荐)
"""

import os
import sys
import shutil
import subprocess
import platform

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
ANDROID_DIR = os.path.join(PROJECT_ROOT, "android_app")
BUILD_DIR = os.path.join(PROJECT_ROOT, ".build")
DIST_DIR = os.path.join(PROJECT_ROOT, "dist")
COMMON_DIR = os.path.join(PROJECT_ROOT, "common")

# 颜色输出
class C:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

def print_step(step, msg):
    print(f"  {C.BLUE}[{step}]{C.RESET} {msg}")

def print_ok(msg):
    print(f"  {C.GREEN}[✓]{C.RESET} {msg}")

def print_err(msg):
    print(f"  {C.RED}[✗]{C.RESET} {msg}")

def print_warn(msg):
    print(f"  {C.YELLOW}[!]{C.RESET} {msg}")

def check_environment():
    """检查打包环境"""
    print(f"\n{C.BOLD}═══ 检查环境 ═══{C.RESET}")

    # 检查 Python
    print_step("1", f"Python: {sys.version.split()[0]}")
    print_ok("Python 版本正常")

    # 检查 buildozer
    try:
        result = subprocess.run(["buildozer", "--version"],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print_ok(f"Buildozer: {result.stdout.strip()}")
        else:
            print_err("Buildozer 未安装")
            print("    安装: pip install buildozer")
            return False
    except FileNotFoundError:
        print_err("Buildozer 未安装")
        print("    安装: pip install buildozer")
        return False

    # 检查 Java
    try:
        result = subprocess.run(["java", "-version"],
                                capture_output=True, text=True)
        print_ok(f"Java: {result.stderr.strip().split(chr(10))[0]}")
    except FileNotFoundError:
        print_warn("Java 未安装 (需要 JDK 8+)")
        print("    安装: sudo apt install openjdk-11-jdk")

    # 检查 Android SDK
    sdk_path = os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME")
    if sdk_path:
        print_ok(f"Android SDK: {sdk_path}")
    else:
        print_warn("ANDROID_SDK_ROOT 未设置")
        print("    请设置: export ANDROID_SDK_ROOT=/path/to/android-sdk")

    # 检查 NDK
    ndk_path = os.environ.get("ANDROID_NDK_HOME")
    if ndk_path:
        print_ok(f"Android NDK: {ndk_path}")
    else:
        print_warn("ANDROID_NDK_HOME 未设置 (buildozer会自动下载)")

    return True

def prepare_build():
    """准备打包文件"""
    print(f"\n{C.BOLD}═══ 准备文件 ═══{C.RESET}")

    # 创建打包目录
    os.makedirs(BUILD_DIR, exist_ok=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    # 复制 common 协议文件到 android_app
    common_dst = os.path.join(ANDROID_DIR, "common")
    if os.path.exists(common_dst):
        shutil.rmtree(common_dst)
    shutil.copytree(COMMON_DIR, common_dst)
    print_ok(f"复制协议文件: {common_dst}")

    # 复制 service.py
    shutil.copy2(os.path.join(ANDROID_DIR, "service.py"),
                 os.path.join(BUILD_DIR, "service.py"))
    print_ok("复制 service.py")

    # 复制 main.py
    shutil.copy2(os.path.join(ANDROID_DIR, "main.py"),
                 os.path.join(BUILD_DIR, "main.py"))
    print_ok("复制 main.py")

    # 复制 boot_complete.py
    shutil.copy2(os.path.join(ANDROID_DIR, "boot_complete.py"),
                 os.path.join(BUILD_DIR, "boot_complete.py"))
    print_ok("复制 boot_complete.py")

    return True

def build_debug():
    """构建Debug版本APK"""
    print(f"\n{C.BOLD}═══ 开始构建 ═══{C.RESET}")
    print_warn("首次构建需要下载SDK/NDK依赖，可能需要30分钟+")
    print()

    os.chdir(ANDROID_DIR)

    try:
        # 清理旧构建
        if os.path.exists(".buildozer"):
            print_step("清理", "移除旧构建缓存...")
            shutil.rmtree(".buildozer")

        # 执行 buildozer
        print_step("构建", "运行: buildozer android debug")
        print(f"{C.YELLOW}--- 构建输出开始 ---{C.RESET}")

        result = subprocess.run(
            ["buildozer", "android", "debug", "-v"],
            cwd=ANDROID_DIR
        )

        print(f"{C.YELLOW}--- 构建输出结束 ---{C.RESET}")

        if result.returncode != 0:
            print_err(f"构建失败 (exit code: {result.returncode})")
            return None

        # 查找生成的APK
        bin_dir = os.path.join(ANDROID_DIR, "bin")
        if os.path.exists(bin_dir):
            apks = [f for f in os.listdir(bin_dir) if f.endswith(".apk")]
            if apks:
                apk_path = os.path.join(bin_dir, apks[0])
                print_ok(f"APK已生成: {apk_path}")

                # 复制到dist目录
                dst = os.path.join(DIST_DIR, apks[0])
                shutil.copy2(apk_path, dst)
                print_ok(f"APK已复制到: {dst}")

                return dst

        print_err("未找到生成的APK文件")
        return None

    except KeyboardInterrupt:
        print_err("\n构建被用户中断")
        return None
    except Exception as e:
        print_err(f"构建异常: {e}")
        return None

def build_release():
    """构建Release版本APK（需要签名）"""
    print(f"\n{C.BOLD}═══ Release构建 ═══{C.RESET}")
    print_warn("Release构建需要签名密钥")

    keystore = input("Keystore路径 (留空跳过): ").strip()
    if not keystore:
        print("跳过Release构建")
        return None

    os.chdir(ANDROID_DIR)
    cmd = ["buildozer", "android", "release"]
    result = subprocess.run(cmd, cwd=ANDROID_DIR)

    if result.returncode == 0:
        bin_dir = os.path.join(ANDROID_DIR, "bin")
        apks = [f for f in os.listdir(bin_dir) if f.endswith(".apk")]
        if apks:
            apk_path = os.path.join(bin_dir, apks[0])
            dst = os.path.join(DIST_DIR, apks[0])
            shutil.copy2(apk_path, dst)
            return dst
    return None

def print_install_guide(apk_path):
    """打印安装指南"""
    size = os.path.getsize(apk_path) / (1024*1024)

    print(f"""
{C.BOLD}{C.GREEN}
╔══════════════════════════════════════════════════════╗
║                    🎉 构建成功!                       ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║  APK文件:                                            ║
║    {apk_path}
║  大小: {size:.1f} MB
║                                                      ║
║  安装方式:                                           ║
║    1. USB调试: adb install -r app-debug.apk          ║
║    2. 文件传输: 复制到手机后点击安装                  ║
║    3. 微信/QQ: 发送APK文件到手机                     ║
║                                                      ║
║  首次安装后:                                         ║
║    1. 授予所有权限(通知/后台/自启动)                  ║
║    2. 关闭电池优化                                    ║
║    3. 锁定后台(防止被清理)                           ║
║    4. 图标会自动隐藏                                  ║
║                                                      ║
║  电脑端使用:                                         ║
║    cd pc_client                                      ║
║    python console_main.py                            ║
║    或                                                ║
║    python main.py  (GUI版本)                         ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
{C.RESET}""")

def main():
    print(f"""
{C.CYAN}{C.BOLD}
  ╔══════════════════════════════════════════════════╗
  ║         📱 APK 自动打包工具  v1.0               ║
  ║     Remote Phone Control — Build System         ║
  ╚══════════════════════════════════════════════════╝
{C.RESET}""")

    # 检查环境
    if not check_environment():
        print_err("环境检查未通过，请先安装依赖")
        sys.exit(1)

    # 准备文件
    if not prepare_build():
        sys.exit(1)

    # 选择构建类型
    print(f"\n{C.BOLD}构建类型:{C.RESET}")
    print("  1) Debug (快速测试)")
    print("  2) Release (正式签名)")
    print("  3) 仅检查环境")

    choice = input(f"\n{C.BOLD}选择 [1]: {C.RESET}").strip() or "1"

    if choice == "1":
        apk_path = build_debug()
        if apk_path:
            print_install_guide(apk_path)
        else:
            sys.exit(1)

    elif choice == "2":
        apk_path = build_release()
        if apk_path:
            print_install_guide(apk_path)

    elif choice == "3":
        print_ok("环境检查完成")

    else:
        print_err("无效选择")

if __name__ == "__main__":
    main()
