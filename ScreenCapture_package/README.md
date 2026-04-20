# 📸 ScreenCapture Bot

> Automated screenshot utility for Windows — runs silently in the system tray, captures your screen on a schedule, and starts automatically every time your PC boots, wakes from sleep, or returns from the lock screen.

**Version:** 1.0.0 | **Platform:** Windows 10 / 11 | **Internal Use Only**

---

## 📋 Table of Contents

1. [What It Does](#what-it-does)
2. [Quick Start — End Users](#quick-start--end-users)
3. [Tray Icon Menu](#tray-icon-menu)
4. [Settings Reference](#settings-reference)
5. [Where Screenshots Are Saved](#where-screenshots-are-saved)
6. [Auto-Start Behaviour](#auto-start-behaviour)
7. [Troubleshooting](#troubleshooting)
8. [For Developers — Building the EXE](#for-developers--building-the-exe)
9. [File Reference](#file-reference)

---

## What It Does

ScreenCapture Bot runs invisibly in the background and takes scheduled screenshots of your full screen. It is designed for daily reporting workflows where periodic screen captures need to be saved automatically.

**Key features:**

- **Two capture modes** — CONFIRM (asks your permission before each capture) or AUTO (fully silent, no prompts)
- **Smart folder organisation** — saves to `OneDrive\Desktop\Screenshots\YYYY-MM-DD\` if OneDrive is available, or `Desktop\Screenshots\YYYY-MM-DD\` otherwise
- **Retry on decline** — in CONFIRM mode, if you click No, it re-asks after a shorter interval instead of waiting the full cycle
- **Four auto-start triggers** — starts on login, workstation unlock, resume from sleep, and cold boot
- **Single instance protection** — never runs two copies at the same time
- **Startup error logging** — if anything goes wrong, a visible popup appears and details are written to `screencapture.log`

---

## Quick Start — End Users

### Step 1 — Receive or download the package

You should have received a folder (or ZIP file) containing these files:

```
ScreenCapture\
    ScreenCapture.exe       ← the application
    install_task.bat        ← run this once to set everything up
    remove_task.bat         ← run this to uninstall auto-start
    task_schedule.xml       ← task definition (used by install_task.bat)
    README.md               ← this file
```

> ⚠️ **Important:** If you received a ZIP file, extract it first.  
> Extract to a **permanent folder** — not your Downloads folder or Desktop.  
> Recommended location: `C:\Tools\ScreenCapture\`  
> The app stores its settings (`config.json`) in the same folder as the EXE. Moving the folder later will reset your settings.

---

### Step 2 — Run the installer

1. Right-click **`install_task.bat`**
2. Select **"Run as administrator"**
3. A black command window will open and run through 4 steps automatically

The installer will:
- ✅ Unblock all files from Windows security restrictions
- ✅ Remove any previous version of the scheduled task
- ✅ Register the Task Scheduler task with your username and EXE path
- ✅ Launch the app immediately — no reboot required

> If you see **"Access Denied"** or nothing happens when you double-click — you must right-click and choose **Run as administrator**. Double-clicking is not sufficient.

---

### Step 3 — Find the tray icon

After the installer runs, look for the **blue circle icon** in your system tray — the bottom-right corner of your taskbar near the clock.

If you do not see it immediately:
1. Click the **▲ up arrow** on the taskbar to expand hidden tray icons
2. The blue circle should appear there

Right-click the blue circle to access all app controls.

---

### Step 4 — Configure your preferences (optional)

The app works out of the box with default settings. To customise:

1. Right-click the blue circle → **⚙️ Settings**
2. Adjust your values (see [Settings Reference](#settings-reference) below)
3. Click **💾 Save Settings**

Changes take effect immediately — no restart needed.

---

## Tray Icon Menu

Right-click the blue circle in the system tray to access:

| Menu Item | What It Does |
|---|---|
| 📸 Take Screenshot Now | Captures the screen immediately, respecting the current mode |
| 📂 Open Screenshots Folder | Opens today's screenshot folder in Windows Explorer |
| ⚙️ Settings | Opens the settings window |
| Mode → AUTO (Silent) | Switches to fully silent background capture |
| Mode → CONFIRM (Ask Me) | Switches to ask-before-capture mode |
| ⏸ Pause | Temporarily stops all scheduled captures |
| ▶ Resume | Resumes the schedule after pausing |
| ❌ Exit | Closes the application |

---

## Settings Reference

Open via: right-click tray icon → **⚙️ Settings**

| Setting | Description | Default |
|---|---|---|
| **Screenshot Interval (minutes)** | How many minutes between each scheduled capture | `25` |
| **Retry Interval if 'No' (minutes)** | In CONFIRM mode: how long to wait before asking again after you click No | `2` |
| **Screenshot Delay (seconds)** | How long to pause before capturing — ensures dialogs are fully dismissed before the screenshot | `1.5` |
| **Mode** | `AUTO` = silent, no dialogs. `CONFIRM` = shows a Yes/No prompt before each capture | `CONFIRM` |

---

## Where Screenshots Are Saved

The app automatically detects the best save location:

| Situation | Save Path |
|---|---|
| OneDrive is configured on your machine | `OneDrive\Desktop\Screenshots\YYYY-MM-DD\HH-MM-SS.png` |
| No OneDrive (local machine only) | `C:\Users\YourName\Desktop\Screenshots\YYYY-MM-DD\HH-MM-SS.png` |

Each day gets its own folder. Screenshots are named by the time they were taken, for example `14-35-22.png` for 2:35:22 PM.

You can open today's folder directly from the tray menu: **📂 Open Screenshots Folder**

---

## Auto-Start Behaviour

After running `install_task.bat`, the app will start automatically in all of the following situations:

| Scenario | Trigger Used | Delay |
|---|---|---|
| You log in to Windows (fresh boot or restart) | At user logon | 15 seconds |
| You unlock your screen (return from lock screen) | On workstation unlock | 5 seconds |
| Your PC wakes from sleep or hibernate | On system resume event | 10 seconds |
| The machine cold-boots (full power-on) | At system startup | 20 seconds |

The delays are intentional — they give Windows time to fully load the desktop and tray before the app tries to start.

**The app will never run as two copies.** If it is already running when a trigger fires, the new launch exits immediately. This is handled both by the Task Scheduler setting ("Do not start a new instance") and by a built-in process check in the app itself.

---

## Troubleshooting

### ❌ "Windows cannot access the specified device, path, or file"

**Cause:** Windows blocked the EXE because it was downloaded from the internet or a network share.

**Fix:** Run `install_task.bat` as Administrator — the installer unblocks all files automatically as its first step.

**Manual fix:** Right-click `ScreenCapture.exe` → Properties → tick the **Unblock** checkbox at the bottom → OK.

---

### ❌ Double-clicked the EXE, cursor spins briefly, then nothing happens

**Cause:** A required library failed to load silently.

**What to check:**
1. Look in the same folder as `ScreenCapture.exe` for a file called **`screencapture.log`**
2. Open it in Notepad — the last `[FATAL]` or `[ERROR]` line will describe exactly what failed
3. If the log does not exist, the EXE could not even start — the most likely cause is the file is still blocked (see above)

---

### ❌ Tray icon is not visible

The icon is in the system tray but may be hidden in the overflow area.

1. Click the **▲ up arrow** on the right side of the taskbar (near the clock)
2. The blue circle should appear in the expanded view
3. To make it always visible: right-click the taskbar → Taskbar settings → Taskbar corner overflow → turn on ScreenCapture

To confirm the app is actually running: press `Ctrl + Shift + Esc` to open Task Manager and look for `ScreenCapture.exe` in the Processes list.

---

### ❌ `install_task.bat` shows "Access Denied" or closes immediately

You ran it by double-clicking. Right-click the file and select **"Run as administrator"**. There is no other way — the Task Scheduler API requires administrator rights to register tasks.

---

### ❌ Screenshots are saving to the wrong folder or not at all

1. Check `screencapture.log` for `[ERROR]` entries related to folder creation or file saving
2. If your Desktop is on a network drive or a restricted path, the app may not have write permission
3. Confirm your Desktop path is accessible: open File Explorer and navigate to `Desktop\Screenshots\`

---

### ❌ The scheduled task is registered but the app never starts on wake/unlock

1. Open **Task Scheduler** (search for it in the Start menu)
2. Find **`ScreenCapture_Bot`** in the Task Scheduler Library
3. Click the **History** tab — if it says "History is disabled", click **Enable All Tasks History** in the right panel, then wait for the next trigger
4. Right-click the task → **Run** to test it manually
5. Check the **Last Run Result** column — code `0x0` means success, anything else is an error code you can search online

---

### ❌ Settings are not saving / config.json permission error

The app must be in a folder where your user account has write permission.

- ✅ `C:\Tools\ScreenCapture\` — works
- ✅ `C:\Users\YourName\Documents\ScreenCapture\` — works
- ❌ `C:\Program Files\ScreenCapture\` — blocked by Windows, requires elevation to write
- ❌ Running directly from a ZIP file or read-only network share — will fail

Move the folder to a writable location and re-run `install_task.bat`.

---

## For Developers — Building the EXE

This section is for IT staff or developers who need to compile or update the EXE.

### Prerequisites

| Requirement | Version | Download |
|---|---|---|
| Python | 3.9 or newer | [python.org](https://www.python.org/downloads/) — tick **"Add Python to PATH"** during install |
| Git | Any recent version | [git-scm.com](https://git-scm.com) |

---

### Step 1 — Get the source files

Place all of these files in one folder on your development machine:

```
ScreenCapture\
    screen_capture.py       ← main application source
    build_exe.bat           ← compiles the EXE
    install_task.bat        ← user installer
    remove_task.bat         ← user uninstaller
    task_schedule.xml       ← task definition template
    requirements.txt        ← Python dependencies
    README.md               ← this file
    assets\
        icon.ico            ← optional app icon (create at favicon.io)
```

---

### Step 2 — Test the script first

Before building the EXE, always verify the Python script runs correctly:

```bash
pip install -r requirements.txt
python screen_capture.py
```

Confirm the blue tray icon appears and all menu items work. If the script fails, fix it before building — a broken script produces a broken EXE.

---

### Step 3 — Build the EXE

Open Command Prompt in your project folder and run:

```
build_exe.bat
```

The script runs 5 steps automatically:
1. Installs / updates all Python dependencies
2. Cleans any previous build output
3. Compiles `screen_capture.py` into a single `ScreenCapture.exe`
4. Assembles the distribution folder with all required files
5. Creates `dist\ScreenCapture_v1.0.0.zip` ready to distribute

**Expected output location:** `dist\ScreenCapture_v1.0.0.zip`

> The build uses `--collect-all pystray`, `--collect-all PIL`, and several `--hidden-import` flags. These are required because `pystray` and `PIL` load their Windows backends dynamically at runtime — PyInstaller cannot detect them through static analysis. Removing these flags produces an EXE that builds without errors but silently fails to show the tray icon.

---

### Step 4 — Distribute to users

Give users the contents of the ZIP (or the ZIP itself to extract):

```
ScreenCapture_v1.0.0.zip
    ScreenCapture.exe
    install_task.bat
    remove_task.bat
    task_schedule.xml
    README.md
```

> ❌ Do **not** include `config.json` in the distribution package — it is generated per-user on first run and contains user-specific settings.

---

### Updating an existing deployment

To push a new version to users:

1. Make your changes to `screen_capture.py`
2. Update `APP_VERSION = "1.x.x"` in the script
3. Run `build_exe.bat` to produce a new ZIP
4. Distribute the new ZIP to users
5. Users extract it to the **same folder** as before (overwriting the old EXE) and re-run `install_task.bat` as Administrator

User settings in `config.json` are preserved across updates because the new EXE reads the existing file and only fills in missing keys from defaults.

---

## File Reference

| File | Purpose | Include in user package? |
|---|---|---|
| `ScreenCapture.exe` | The compiled application | ✅ Yes |
| `install_task.bat` | Installs Task Scheduler task and unblocks EXE | ✅ Yes |
| `remove_task.bat` | Removes the Task Scheduler task | ✅ Yes |
| `task_schedule.xml` | Task definition template (used by installer) | ✅ Yes |
| `README.md` | This file | ✅ Yes |
| `screen_capture.py` | Application source code | ❌ Dev only |
| `build_exe.bat` | Compiles the EXE from source | ❌ Dev only |
| `requirements.txt` | Python dependencies for development | ❌ Dev only |
| `config.json` | Per-user settings — auto-created on first run | ❌ Never distribute |
| `screencapture.log` | Runtime log — auto-created | ❌ Never distribute |

---

*For support, contact your IT administrator or the person who provided this tool.*
