# Installation Guide (Windows)

## Part 1: PC Side (Do this first - works today!)

### Step 1: Install Python

1. Download: https://www.python.org/downloads/
2. Run installer
3. **IMPORTANT**: Check "Add Python to PATH" at bottom
4. Click "Install Now"
5. Verify: Open CMD, type `python --version`

### Step 2: Install Dependencies

Open CMD in the project folder, then:

```cmd
pip install kivy colorama
```

If pip is slow, use mirror:
```cmd
pip install kivy colorama -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Step 3: Run

**Easiest way** - double-click in File Explorer:
```
launch_ring.bat    <-- One-click ring!
```

**Or from CMD:**
```cmd
cd D:\RemoteControlPhone
python run_find_phone.py
```

**Or in PyCharm:**
1. File -> Open -> Select folder
2. Right-click `run_find_phone.py` -> Run
3. Or create run config (see `pycharm_run_configs.md`)

### Step 4 (Optional): Package as .exe

Want to share with friends? Make it a standalone .exe:

```cmd
pip install pyinstaller
python pc_client\build_exe.py
```

Choose `4` (Build ALL) -> Wait 3-5 min -> Check `dist_exe/` folder

Or simply double-click `build_exe.bat` and choose `4`.

---

## Part 2: Phone APK (Three ways)

### Method A: GitHub Actions (RECOMMENDED)

No Linux needed. No SDK needed. FREE.

1. Go to https://github.com -> Sign up
2. New repository -> Name: `phone-controller` -> Create
3. Upload ALL project files (drag & drop the folder contents)
4. Go to Actions tab -> Click "Build Android APK"
5. Click "Run workflow" -> Wait 15-20 min
6. Download APK from Artifacts section

Detailed guide: See `GITHUB_ACTIONS_README.md`

### Method B: WSL

```powershell
# Admin PowerShell
wsl --install -d Ubuntu-22.04
```

After reboot, in Ubuntu terminal:
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv git zip unzip openjdk-11-jdk
pip3 install buildozer cython kivy
# Copy project to WSL, then:
cd android_app
buildozer android debug
# APK in: bin/*.apk
```

### Method C: Docker

```cmd
docker run --rm -v "%cd%:/app" -w /app kivy/buildozer:latest buildozer android debug
```

---

## Part 3: Install APK on Phone

### Via USB (ADB)
```cmd
adb install -r android_system_svc-debug.apk
```

### Via File Transfer
1. Copy APK to phone (USB/Bluetooth/WeChat/QQ)
2. On phone: Settings -> Security -> Allow Unknown Sources
3. Open file manager -> Tap APK -> Install

### First Run Setup
1. Open app -> Setup Wizard appears
2. Grant ALL permissions
3. Enable battery optimization OFF
4. Enable auto-start
5. Hide icon
6. Start background service

---

## Part 4: Daily Usage

1. Make sure PC and phone on same WiFi
2. On PC: double-click `launch_ring.bat`
3. Enter phone IP (or let it auto-scan)
4. Click CONNECT
5. Click RING -> Phone rings at MAX volume!
6. Find phone -> Press Enter to stop

---

## Troubleshooting

| Problem | Solution |
|---------|-----------|
| "Python not found" | Reinstall Python, check "Add to PATH" |
| "pip not recognized" | Use `python -m pip install ...` |
| Kivy install fails | Update pip: `python -m pip install --upgrade pip` |
| Can't connect to phone | Same WiFi? APK running? Firewall? |
| APK won't install | Enable "Unknown Sources" in Settings |
| Antivirus blocks .exe | Add exception for project folder |
| .bat shows error | Run from CMD to see full error |
| Port 9527 blocked | Windows Firewall -> Allow port 9527 |
| Phone not in scan | Check phone IP: Settings -> WiFi -> Details |

---

## Firewall Setup (Windows)

If phone can't be reached, allow port 9527:

```cmd
netsh advfirewall firewall add rule name="PhoneCtrl" dir=in action=allow protocol=TCP localport=9527
```

Or manually:
1. Windows Defender Firewall -> Advanced Settings
2. Inbound Rules -> New Rule
3. Port -> TCP -> 9527 -> Allow -> All Profiles -> Name: PhoneCtrl
