# PyCharm Run Configurations

## Quick Setup (3 steps)

### Step 1: Open Project
File -> Open -> Select `RemoteControlPhone` folder

### Step 2: Install Dependencies
Bottom panel -> Terminal tab -> type:
```
pip install kivy colorama
```

### Step 3: Create Run Configurations
Run -> Edit Configurations -> `+` -> Python

---

## Configuration A: One-Click Ring (RECOMMENDED)

| Setting | Value |
|---------|-------|
| Name | `RingPhone` |
| Script path | `D:\RemoteControlPhone\run_find_phone.py` |
| Python interpreter | Python 3.10+ |
| Working directory | `D:\RemoteControlPhone` |

## Configuration B: GUI Control Panel

| Setting | Value |
|---------|-------|
| Name | `PhoneGUI` |
| Script path | `D:\RemoteControlPhone\run_pc_gui.py` |
| Python interpreter | Python 3.10+ |
| Working directory | `D:\RemoteControlPhone` |

## Configuration C: Console Mode

| Setting | Value |
|---------|-------|
| Name | `PhoneConsole` |
| Script path | `D:\RemoteControlPhone\pc_client\run_console.py` |
| Python interpreter | Python 3.10+ |
| Working directory | `D:\RemoteControlPhone` |
| Run in terminal | CHECK THIS |

## Configuration D: Build EXE

| Setting | Value |
|---------|-------|
| Name | `BuildEXE` |
| Script path | `D:\RemoteControlPhone\pc_client\build_exe.py` |
| Python interpreter | Python 3.10+ |
| Working directory | `D:\RemoteControlPhone` |

---

## Running

Click the green ▶️ button next to the config name.

Or right-click any .py file -> Run.

## Debugging

Set breakpoints by clicking in the gutter (left margin).
Click the bug icon 🐛 to start debugging.

## Tips

- If PyCharm says "No Python interpreter", go to File -> Settings -> Project -> Python Interpreter -> Add
- If imports fail, check Working Directory is set to project root
- Use the Terminal tab for pip commands (not the Python Console)
- Enable "Emulate terminal in output console" for better console experience
