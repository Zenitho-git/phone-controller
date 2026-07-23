# Phone Remote Ring Controller - Windows Edition

> Your phone got confiscated? Use your PC to make it ring!

## The Problem You're Having

If you see errors like `ModuleNotFoundError: No module named 'kivy'`,
it just means Python dependencies aren't installed yet. That's normal!

## The Fix (One-Time Setup)

### Option A: Double-click Installer (Easiest)

1. Extract ZIP to any folder (e.g. `D:\RemoteControlPhone\`)
2. **Double-click `install_deps.bat`**
3. Wait 2-5 minutes for Kivy to download
4. Done! Now you can run the programs

### Option B: Run Setup Script

```
python setup_windows.py
```

This guides you through everything step by step.

### Option C: PyCharm Terminal

1. Open project in PyCharm
2. Bottom panel -> Terminal tab
3. Type: `pip install kivy colorama`
4. Wait for install to finish

### Option D: Command Line (CMD)

```cmd
cd D:\RemoteControlPhone
python -m pip install kivy colorama
```

If download is slow, use mirror:
```cmd
python -m pip install kivy colorama -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## Running the Programs

After dependencies are installed:

| Double-click this | What happens |
|---|---|
| `launch_ring.bat` | Scans network, finds phone, rings it! |
| `launch_gui.bat` | Opens graphical control panel |
| `launch_console.bat` | Opens command-line console |
| `check_env.bat` | Checks if everything is set up |
| `install_deps.bat` | Installs/repairs dependencies |
| `build_exe.bat` | Packages into .exe files |

## If You're Using PyCharm

1. File -> Open -> Select the folder
2. Terminal tab: `pip install kivy colorama`
3. Right-click `run_find_phone.py` -> Run
4. Or create run configs (see `pycharm_run_configs.md`)

## File Overview

```
RemoteControlPhone/
|
|-- install_deps.bat       <-- Run this FIRST (installs Kivy)
|-- setup_windows.py       <-- Alternative setup (Python)
|-- launch_ring.bat        <-- Double-click to ring phone
|-- launch_gui.bat         <-- Double-click for GUI
|-- launch_console.bat     <-- Double-click for console
|-- check_env.bat          <-- Check if ready
|-- build_exe.bat          <-- Package as .exe
|
|-- run_find_phone.py       <-- Entry: one-click ring
|-- run_pc_gui.py           <-- Entry: GUI panel
|-- quick_start.py          <-- Core ring logic
|
|-- pc_client/              <-- PC source code
|   |-- client.py           <-- Socket client
|   |-- main.py             <-- GUI (Kivy)
|   |-- console_main.py     <-- CLI version
|   |-- build_exe.py        <-- PyInstaller script
|
|-- common/
|   |-- protocol.py         <-- Message protocol
|
|-- android_app/            <-- Phone source (needs APK build)
|
|-- README.md               <-- This file
|-- INSTALL_GUIDE.md        <-- Full install guide
|-- GITHUB_ACTIONS_README.md <-- Build APK via GitHub
```

## Building the Phone APK

Windows can't compile APKs directly. Use GitHub Actions (free):

1. Create GitHub account
2. Create new repo, upload project files
3. Go to Actions tab -> auto-build starts
4. Wait 15-20 min -> Download APK

See `GITHUB_ACTIONS_README.md` for details.

## Troubleshooting

| Error | Fix |
|-------|-----|
| `No module named 'kivy'` | Run `install_deps.bat` |
| `Python not found` | Install Python 3.10+, check "Add to PATH" |
| `pip install` very slow | Use mirror: `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| Can't connect to phone | Same WiFi? APK running? Firewall port 9527? |
| `.bat` still shows errors | Right-click -> Run as Administrator |

## Requirements

- Windows 10/11
- Python 3.10+ (check "Add to PATH" during install!)
- ~500MB free disk space (for Kivy)
- Same WiFi as phone

---

**Questions? Check INSTALL_GUIDE.md for more details.**
