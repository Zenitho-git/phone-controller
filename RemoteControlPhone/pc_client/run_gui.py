"""
Windows 快速启动脚本 — 双击即可运行
解决 Windows 下路径和编码问题
"""

import os
import sys
import subprocess

# 设置控制台编码为UTF-8 (解决中文乱码)
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")
    os.environ["PYTHONIOENCODING"] = "utf-8"

# 将项目根目录加入路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# 启动GUI
from pc_client.main import RemoteControlApp

if __name__ == "__main__":
    RemoteControlApp().run()
