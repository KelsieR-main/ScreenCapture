# 📸 ScreenCapture

A lightweight Windows utility that runs silently in the system tray and takes automated screenshots on a configurable schedule. Supports **AUTO** (silent) and **CONFIRM** (ask-before-capture) modes, auto-starts on login/unlock/resume from sleep, and checks GitHub for updates automatically.

---

## 📋 Table of Contents

1. [Features](#features)
2. [For End Users — Quick Install](#for-end-users--quick-install)
3. [Settings Explained](#settings-explained)
4. [Tray Icon Menu](#tray-icon-menu)
5. [For Developers — Full Setup Guide](#for-developers--full-setup-guide)
6. [Building the .exe](#building-the-exe)
7. [Publishing to GitHub](#publishing-to-github)
8. [How Auto-Update Works](#how-auto-update-works)
9. [File Reference](#file-reference)
10. [Troubleshooting](#troubleshooting)

---

## Features

- 🔄 **Two modes**: AUTO (fully silent) and CONFIRM (asks before each capture)
- ⏱️ **Configurable intervals**: Set how often to capture and how often to re-prompt on "No"
- 🗂️ **Organized output**: Saves to `Desktop\Screenshots\YYYY-MM-DD\HH-MM-SS.png` automatically
- 🚀 **Auto-start**: Task Scheduler integration — starts on login, unlock, and resume from sleep
- 🔔 **Toast notifications**: Windows notifications for every capture and status change
- 🔁 **Auto-update**: Checks your GitHub repo for a newer version on every launch
- 🛡️ **Single instance**: Prevents duplicate processes from running

---

## For End Users — Quick Install

> These steps are for workstation users who just want to run the app. No coding required.

### Step 1 — Download the release package

1. Go to the **[Releases](../../releases/latest)** page of this repository
2. Download the file named **`ScreenCapture_v1.0.0.zip`** (or the latest version)
3. **Extract** the ZIP to a permanent folder, for example:
   ```
   C:\Tools\ScreenCapture\
   ```
   > ⚠️ Do NOT run it from your Downloads folder or the Desktop — the app saves its config in the same folder as the .exe.

### Step 2 — Run the app

Double-click **`ScreenCapture.exe`**

A blue circle icon will appear in your **system tray** (bottom-right corner of your taskbar, near the clock). You may need to click the **▲ arrow** to see it.

### Step 3 — Set up auto-start (optional but recommended)

This step makes the app start automatically every time you log in, unlock your screen, or resume from sleep.

1. Right-click **`install_task.bat`**
2. Select **"Run as administrator"**
3. A confirmation message will appear: `[SUCCESS] Task "ScreenCapture_AutoStart" registered successfully.`

That's it. The app will now start automatically on this workstation.

> To **remove** the auto-start, run `remove_task.bat` as administrator instead.

### Step 4 — Configure your preferences

1. Right-click the **blue circle** in the system tray
2. Click **⚙️ Settings**
3. Adjust your settings (see [Settings Explained](#settings-explained) below)
4. Click **💾 Save Settings**

---

## Settings Explained

| Setting | What it does | Default |
|---|---|---|
| **Screenshot Interval (minutes)** | How many minutes between each scheduled screenshot | `25` |
| **Retry Interval if 'No' (minutes)** | If you click "No" in CONFIRM mode, how many minutes before it asks again | `2` |
| **Screenshot Delay (seconds)** | How long to wait after the dialog closes before taking the screenshot (prevents capturing the dialog itself) | `1.5` |
| **Mode** | `AUTO` = silent, no prompts. `CONFIRM` = shows a Yes/No dialog before each capture | `CONFIRM` |

---

## Tray Icon Menu

Right-click the blue circle in the system tray to access:

| Menu Item | Action |
|---|---|
| 📸 Take Screenshot Now | Immediately triggers a screenshot (respects current mode) |
| 📂 Open Screenshots Folder | Opens today's screenshot folder in Windows Explorer |
| ⚙️ Settings | Opens the settings window |
| Mode → AUTO | Switch to silent background mode |
| Mode → CONFIRM | Switch to ask-before-capture mode |
| ⏸ Pause | Temporarily stop all scheduled screenshots |
| ▶ Resume | Resume after pausing |
| ❌ Exit | Close the application |

---

## For Developers — Full Setup Guide

> Follow these steps to set up the project on your development machine, customize it, and publish it to GitHub so users always get the latest version.

### Prerequisites

- Windows 10 or 11
- Python 3.9 or newer — download from [python.org](https://www.python.org/downloads/)
  - During install, check **"Add Python to PATH"**
- Git — download from [git-scm.com](https://git-scm.com/download/win)
- A GitHub account — [github.com](https://github.com)

---

### Step 1 — Clone or create your repository

**Option A — Start fresh (recommended for first-time setup):**

1. Go to [github.com/new](https://github.com/new)
2. Repository name: `ScreenCapture`
3. Set it to **Public**
4. Check **"Add a README file"**
5. Click **Create repository**

Then clone it to your machine:
```bash
git clone https://github.com/YOUR_USERNAME/ScreenCapture.git
cd ScreenCapture
```

**Option B — Use an existing folder:**
```bash
cd C:\path\to\your\project
git init
git remote add origin https://github.com/YOUR_USERNAME/ScreenCapture.git
```

---

### Step 2 — Copy the project files

Copy all the following files into your cloned/project folder:

```
ScreenCapture\
├── screen_capture.py       ← Main application
├── version.json            ← Version tracker (read by auto-updater)
├── requirements.txt        ← Python dependencies
├── install_task.bat        ← Task Scheduler installer for end users
├── remove_task.bat         ← Task Scheduler remover
├── task_schedule.xml       ← Task definition (used by install_task.bat)
├── build_exe.bat           ← Builds the .exe file
├── .gitignore              ← Tells Git what to ignore
├── README.md               ← This file
└── assets\
    └── icon.ico            ← App icon (create or download a .ico file)
```

> **Icon tip**: You can create a free `.ico` file at [icoconvert.com](https://icoconvert.com) or [favicon.io](https://favicon.io). Save it as `assets\icon.ico`.

---

### Step 3 — Update YOUR_USERNAME in the code

Open `screen_capture.py` in any text editor (Notepad, VS Code, etc.) and find these two lines near the top:

```python
GITHUB_USER = "YOUR_USERNAME"
GITHUB_REPO = "ScreenCapture"
```

Replace `YOUR_USERNAME` with your actual GitHub username. For example:
```python
GITHUB_USER = "jsmith"
GITHUB_REPO = "ScreenCapture"
```

Save the file.

---

### Step 4 — Install Python dependencies

Open **Command Prompt** in your project folder and run:

```bash
pip install -r requirements.txt
```

Test that the app runs correctly:
```bash
python screen_capture.py
```

You should see the blue tray icon appear. If it works, press `Ctrl+C` to stop it and proceed.

---

### Step 5 — Push your files to GitHub

```bash
git add .
git commit -m "Initial release v1.0.0"
git push origin main
```

Go to `https://github.com/YOUR_USERNAME/ScreenCapture` and verify all files are visible.

---

## Building the .exe

The `.exe` is a self-contained executable — end users do **not** need Python installed to run it.

### Build steps

1. Open **Command Prompt** in your project folder
2. Run:
   ```bash
   build_exe.bat
   ```
3. When complete, your executable will be at:
   ```
   dist\ScreenCapture.exe
   ```

### Create the distribution package

Package these files together into a ZIP for your users:

```
ScreenCapture_v1.0.0.zip
├── ScreenCapture.exe
├── install_task.bat
├── remove_task.bat
└── task_schedule.xml
```

> `config.json` is **not** included — it gets created automatically when the user runs the app for the first time.

---

## Publishing to GitHub

### Create a GitHub Release

1. Go to your repository on GitHub
2. Click **Releases** (right side panel) → **Draft a new release**
3. Click **Choose a tag** → type `v1.0.0` → **Create new tag**
4. Set the title: `ScreenCapture v1.0.0`
5. Write release notes describing what changed
6. Drag and drop your **`ScreenCapture_v1.0.0.zip`** into the assets area
7. Click **Publish release**

### Update version.json for future releases

Every time you release a new version:

1. Edit `version.json` and bump the version number:
   ```json
   {
       "version": "1.1.0",
       "release_notes": "Fixed X, added Y.",
       "download_url": "https://github.com/YOUR_USERNAME/ScreenCapture/releases/latest"
   }
   ```

2. Update `APP_VERSION` in `screen_capture.py` to match:
   ```python
   APP_VERSION = "1.1.0"
   ```

3. Rebuild the `.exe`, package it, and create a new GitHub Release.

The auto-updater in the app compares its own version against `version.json` on GitHub. If they differ, it notifies the user and (for script users) downloads the update automatically.

---

## How Auto-Update Works

```
App starts
    │
    ├─► Fetch https://raw.githubusercontent.com/.../version.json
    │
    ├─► Compare remote version vs APP_VERSION
    │
    ├─► If different:
    │       ├─► Show "Updating..." notification
    │       ├─► Download new screen_capture.py from GitHub
    │       ├─► Replace current script file
    │       └─► Relaunch app automatically
    │
    └─► If same: continue normally (no action)
```

> **Note for .exe users**: The auto-updater currently notifies users when a new version is available and directs them to the GitHub Releases page. Full in-place .exe replacement is a future enhancement.

You can **disable** the auto-update per-user by editing `config.json` in the same folder as the app:
```json
{
    "auto_update": false
}
```

---

## File Reference

| File | Purpose |
|---|---|
| `screen_capture.py` | Main application source code |
| `version.json` | Version identifier — checked by the auto-updater on every launch |
| `requirements.txt` | Python package dependencies |
| `install_task.bat` | Registers the Task Scheduler entry (run as Administrator) |
| `remove_task.bat` | Removes the Task Scheduler entry (run as Administrator) |
| `task_schedule.xml` | Task definition template — used by `install_task.bat` |
| `build_exe.bat` | Compiles `screen_capture.py` into a standalone `.exe` |
| `config.json` | User settings — created automatically, not committed to Git |
| `screencapture.log` | Runtime log — created automatically, not committed to Git |

---

## Troubleshooting

### The tray icon doesn't appear
- Make sure no other instance is already running. Open **Task Manager** (Ctrl+Shift+Esc), look for `ScreenCapture.exe` or `python.exe`, and end any existing processes.

### Screenshots are not saving
- Check that `Desktop\Screenshots\` is accessible and not blocked by permissions.
- Open `screencapture.log` (in the same folder as the .exe) to see detailed error messages.

### The Task Scheduler task isn't working
- Make sure you ran `install_task.bat` as **Administrator**.
- Open **Task Scheduler** (search for it in the Start menu), find `ScreenCapture_AutoStart`, and check the **History** tab for errors.

### The auto-updater breaks the app
- Delete `screen_capture.py`, re-download it from the [Releases](../../releases/latest) page, and set `"auto_update": false` in `config.json`.

### install_task.bat says "Access Denied"
- Right-click the file → **Run as administrator**. Running it normally (double-click) is not sufficient.

---

## License

MIT License — free to use, modify, and distribute.
