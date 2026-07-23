# Windows Quick Install Guide

## First Time Setup (Do This Once)

### Step 1: Install Python (if not already)

1. Go to https://www.python.org/downloads/
2. Download "Python 3.12.x" (or 3.11, 3.10)
3. Run the installer
4. **IMPORTANT**: On first screen, CHECK THE BOX that says:
   "[x] Add Python to PATH"
5. Click "Install Now"
6. Verify: Open CMD, type `python --version`

### Step 2: Install Project Dependencies

**Easiest way:**
Double-click `install_deps.bat` in the project folder.
Wait 2-5 minutes.

**Or via PyCharm:**
1. Open project folder in PyCharm
2. Bottom panel -> Terminal
3. Type: `pip install kivy colorama`

**Or via CMD:**
```
cd D:\RemoteControlPhone
python -m pip install kivy colorama
```

### Step 3: Run It!

Double-click `launch_ring.bat` -> Phone rings!

---

## What Each File Does

### Setup Files (use once)
| File | Purpose |
|------|---------|
| `install_deps.bat` | Installs Kivy + dependencies |
| `setup_windows.py` | Python setup wizard |
| `check_env.bat` | Checks if everything is ready |

### Launch Files (use daily)
| File | Purpose |
|------|---------|
| `launch_ring.bat` | One-click ring (scan + connect + ring) |
| `launch_gui.bat` | Full GUI control panel |
| `launch_console.bat` | Command-line console |
| `build_exe.bat` | Package into standalone .exe |

### Python Entry Points
| File | Purpose |
|------|---------|
| `run_find_phone.py` | Main entry - one-click ring |
| `run_pc_gui.py` | GUI entry point |
| `quick_start.py` | Core ring logic |

---

## Common Issues & Fixes

### "pip install kivy" is very slow or times out

Use the China mirror (much faster):
```
python -m pip install kivy -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Or set it permanently:
```
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

### "Kivy installation fails with error"

1. Update pip first: `python -m pip install --upgrade pip`
2. Try installing with no cache: `python -m pip install --no-cache-dir kivy`
3. If still failing, try older version: `python -m pip install kivy==2.1.0`

### "Python is not recognized"

Python wasn't added to PATH. Fix:
1. Search "Environment Variables" in Windows
2. Edit "Path" -> Add `C:\Python312\` (or your install path)
3. Or reinstall Python and check "Add to PATH"

### "Access denied" when running .bat

Right-click the .bat file -> "Run as Administrator"

### Phone not found / can't connect

1. Phone and PC must be on **same WiFi network**
2. Phone APK must be installed and running
3. Windows Firewall: allow port 9527
   ```
   netsh advfirewall firewall add rule name="PhoneCtrl" dir=in action=allow protocol=TCP localport=9527
   ```
4. Test: `ping <phone_ip>` from CMD

### Antivirus blocks the program

False positive. Add the project folder to your antivirus whitelist.

---

## Verifying Everything Works

Double-click `check_env.bat`. You should see:

```
[OK] Python is installed
[OK] Kivy x.x.x
[OK] Colorama installed
[OK] PyInstaller x.x.x (or "not installed" - that's OK)
[OK] run_find_phone.py
[OK] pc_client\client.py
[OK] common\protocol.py
[OK] android_app\service.py
```

If all show [OK], you're ready to go!

---

## PyCharm Users

1. File -> Open -> Select project folder
2. Wait for indexing to finish
3. Terminal tab at bottom: `pip install kivy colorama`
4. Right-click `run_find_phone.py` -> Run
5. Or create run config (see `pycharm_run_configs.md`)

---

## Making .exe Files (Optional)

Want to share with friends who don't have Python?

1. Double-click `build_exe.bat`
2. Choose `4` (Build ALL)
3. Wait 3-5 minutes
4. Check `dist_exe/` folder for 3 .exe files

Or in PyCharm Terminal:
```
cd pc_client
python build_exe.py
```

---

## Need More Help?

- Full guide: `INSTALL_GUIDE.md`
- Architecture: `ARCHITECTURE.md`
- PyCharm config: `pycharm_run_configs.md`
- APK building: `GITHUB_ACTIONS_README.md`
