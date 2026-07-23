"""
Windows 用户专用 — WSL 打包 APK 指南脚本
Windows 不能直接打包 Android APK，需要 Linux 环境
这个脚本帮助你通过 WSL (Windows Subsystem for Linux) 来打包

使用方法:
  方式1: 在 WSL 终端中直接运行 buildozer
  方式2: 使用 GitHub Actions 自动打包 (推荐)
  方式3: 使用 Docker 容器打包
"""

import os
import sys
import webbrowser

GUIDE = r"""
╔════════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║        📱 APK 打包指南 (Windows 用户)                                ║
║                                                                      ║
╚════════════════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────────────┐
│ 方式 1: GitHub Actions 自动打包 (★ 最推荐 ★)                        │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  不需要安装任何东西！免费、云端打包                                  │
│                                                                      │
│  步骤:                                                               │
│  1. 注册 GitHub 账号 (github.com)                                    │
│  2. 创建新仓库 (New Repository)                                      │
│  3. 上传本项目所有文件                                               │
│  4. 添加 .github/workflows/build_apk.yml (已提供)                   │
│  5. 点 Actions → 自动开始打包                                        │
│  6. 等待 15-20 分钟 → 下载 APK                                      │
│                                                                      │
│  优点: ✓ 免费 ✓ 全自动 ✓ 不需要Linux ✓ 不需要SDK                    │
│  缺点: ✗ 需要GitHub账号                                              │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│ 方式 2: WSL (Windows Subsystem for Linux)                           │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  在 Windows 里跑一个 Ubuntu 子系统                                    │
│                                                                      │
│  步骤:                                                               │
│  1. 管理员打开 PowerShell                                            │
│  2. 执行: wsl --install -d Ubuntu                                    │
│  3. 重启电脑                                                         │
│  4. 打开 Ubuntu 终端                                                 │
│  5. 安装依赖:                                                        │
│     sudo apt update                                                  │
│     sudo apt install -y python3-pip python3-venv git zip unzip      │
│     pip3 install buildozer cython kivy                               │
│  6. 安装 Android SDK:                                                │
│     export ANDROID_SDK_ROOT=~/Android/Sdk                            │
│     # 下载 Android cmdline-tools                                     │
│     # 用 sdkmanager 安装 platform-tools, platforms;android-31,       │
│     #   build-tools;31.0.0, ndk;23.1.7779620                        │
│  7. 把项目文件复制到 WSL (直接拖进 Ubuntu 窗口)                      │
│  8. cd android_app && buildozer android debug                       │
│  9. APK 在 android_app/bin/ 目录                                     │
│                                                                      │
│  优点: ✓ 完全本地 ✓ 可调试                                           │
│  缺点: ✗ 配置复杂 ✗ 首次下载SDK约5GB                                │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│ 方式 3: Docker 容器                                                  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  一键启动打包环境                                                     │
│                                                                      │
│  步骤:                                                               │
│  1. 安装 Docker Desktop for Windows                                  │
│  2. 执行:                                                            │
│     docker run --rm -v %cd%:/app -w /app kivy/buildozer:latest       │
│       buildozer android debug                                        │
│                                                                      │
│  优点: ✓ 环境隔离 ✓ 一键搞定                                         │
│  缺点: ✗ 需要Docker ✗ 首次拉取镜像较大                              │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│ 方式 4: 找我帮你打包 (最简单)                                        │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  如果你实在搞不定打包环境:                                            │
│  → 把项目代码发给会Android开发的朋友                                  │
│  → 或用 GitHub Actions (方式1) 全自动                                │
│  → 或把代码放到云端IDE (如 Replit) 打包                              │
│                                                                      │
╚════════════════════════════════════════════════════════════════════════╝
"""


def main():
    print(GUIDE)

    print("选择方式查看详细步骤:")
    print("  1) GitHub Actions (推荐)")
    print("  2) WSL")
    print("  3) Docker")
    print("  0) 退出")

    choice = input("\n选择: ").strip()

    if choice == "1":
        show_github_actions_guide()
    elif choice == "2":
        show_wsl_guide()
    elif choice == "3":
        show_docker_guide()

    input("\n按回车退出...")


def show_github_actions_guide():
    """显示 GitHub Actions 详细步骤"""
    print(r"""
┌────────────────────────────────────────────────────────────────┐
│  GitHub Actions 自动打包 — 详细步骤                            │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  1. 打开 https://github.com 注册/登录                          │
│                                                                │
│  2. 点右上角 + → New repository                                │
│     - Repository name: phone-controller                        │
│     - 选 Public (私有也行)                                     │
│     - 勾选 Add a README file                                   │
│     - 点 Create repository                                     │
│                                                                │
│  3. 在仓库页面点 Add file → Upload files                       │
│     - 把 RemoteControlPhone/ 目录下所有文件拖进去              │
│     - Commit message: "Add project files"                     │
│     - 点 Commit changes                                       │
│                                                                │
│  4. 创建 Actions 工作流:                                       │
│     - 点仓库顶部 Actions 标签                                  │
│     - 搜索 "Android" 或 "Buildozer"                           │
│     - 或直接创建 .github/workflows/build_apk.yml              │
│                                                                │
│  5. 等待打包完成:                                              │
│     - Actions 页面会显示进度                                   │
│     - 大约 15-20 分钟                                          │
│     - 完成后下载 Artifacts (包含APK)                           │
│                                                                │
│  6. 下载 APK:                                                  │
│     - 点最新一次的 Action run                                  │
│     - 底部 Artifacts 区域 → 下载 apk-output                   │
│     - 解压得到 .apk 文件                                       │
│                                                                │
│  提示: 本项目已包含 .github/workflows/build_apk.yml 文件       │
│        上传后会自动识别并执行打包                               │
└────────────────────────────────────────────────────────────────┘
""")
    # 打开GitHub
    try:
        webbrowser.open("https://github.com/new")
    except:
        pass


def show_wsl_guide():
    """显示 WSL 详细步骤"""
    print(r"""
┌────────────────────────────────────────────────────────────────┐
│  WSL 打包 — 详细步骤                                            │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  第一步: 安装 WSL                                               │
│  ─────────────────                                              │
│  1. 管理员身份打开 PowerShell (右键开始菜单)                    │
│  2. 执行:                                                       │
│     wsl --install -d Ubuntu-22.04                              │
│  3. 等待安装完成，重启电脑                                      │
│  4. 开机后自动打开 Ubuntu 终端                                  │
│  5. 设置用户名和密码                                            │
│                                                                │
│  第二步: 安装 Python 和 Buildozer                               │
│  ─────────────────                                              │
│  sudo apt update && sudo apt upgrade -y                        │
│  sudo apt install -y python3-pip python3-venv git \            │
│      zip unzip openjdk-11-jdk autoconf libtool pkg-config \    │
│      zlib1g-dev libncurses5-dev libncursesw5-dev \            │
│      ccache libltdl-dev                          │
│                                                                │
│  pip3 install --upgrade pip                                     │
│  pip3 install buildozer cython kivy                             │
│                                                                │
│  第三步: 安装 Android SDK + NDK                                 │
│  ─────────────────                                              │
│  mkdir -p ~/Android/cmdline-tools                               │
│  cd ~/Android/cmdline-tools                                     │
│  wget https://dl.google.com/android/repository/...              │
│       commandlinetools-linux-11076708_latest.zip                │
│  unzip commandlinetools-linux-*.zip                             │
│  mv cmdline-tools latest                                        │
│                                                                │
│  export ANDROID_SDK_ROOT=~/Android/Sdk                          │
│  mkdir -p $ANDROID_SDK_ROOT                                     │
│                                                                │
│  ~/Android/cmdline-tools/latest/bin/sdkmanager \               │
│      --sdk_root=$ANDROID_SDK_ROOT \                             │
│      "platform-tools" "platforms;android-31" \                  │
│      "build-tools;31.0.0" "ndk;23.1.7779620"                  │
│                                                                │
│  第四步: 复制项目并打包                                         │
│  ─────────────────                                              │
│  # 在 Windows 文件管理器中把项目复制到:                         │
│  # \\wsl$\Ubuntu\home\你的用户名\                                │
│  # 或直接在 WSL 中用 git clone                                  │
│                                                                │
│  cd ~/RemoteControlPhone/android_app                            │
│  buildozer android debug                                        │
│                                                                │
│  第五步: 取出 APK                                               │
│  ─────────────────                                              │
│  # APK 路径:                                                    │
│  ~/RemoteControlPhone/android_app/bin/*.apk                     │
│                                                                │
│  # 在 Windows 文件管理器中访问:                                  │
│  # \\wsl$\Ubuntu\home\用户名\...\bin\                         │
│  # 复制出来安装到手机                                            │
│                                                                │
└────────────────────────────────────────────────────────────────┘
""")


def show_docker_guide():
    """显示 Docker 详细步骤"""
    print(r"""
┌────────────────────────────────────────────────────────────────┐
│  Docker 打包 — 详细步骤                                         │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  第一步: 安装 Docker Desktop                                    │
│  ─────────────────                                              │
│  1. 下载: https://www.docker.com/products/docker-desktop/      │
│  2. 安装并启动 Docker Desktop                                   │
│  3. 确认安装成功: docker --version                              │
│                                                                │
│  第二步: 一键打包                                               │
│  ─────────────────                                              │
│  打开 CMD/PowerShell，进入项目目录:                             │
│  cd C:\path\to\RemoteControlPhone                              │
│                                                                │
│  执行:                                                          │
│  docker run --rm ^                                              │
│    -v "%cd%:/app" ^                                             │
│    -w /app ^                                                    │
│    kivy/buildozer:latest ^                                      │
│    buildozer android debug                                      │
│                                                                │
│  等待 20-30 分钟...                                            │
│  APK 自动出现在 android_app/bin/ 目录                          │
│                                                                │
│  第三步: 安装到手机                                              │
│  ─────────────────                                              │
│  adb install -r android_app\bin\*.apk                          │
│  或通过微信/QQ发送到手机安装                                     │
│                                                                │
│  提示: Docker 方式第一次很慢(下载镜像)，之后很快               │
│                                                                │
└────────────────────────────────────────────────────────────────┘
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n已退出")
        sys.exit(0)
