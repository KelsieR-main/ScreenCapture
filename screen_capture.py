"""
ScreenCapture - Automated screenshot tool with tray icon, auto-updater, and task scheduler support.
GitHub: https://github.com/YOUR_USERNAME/ScreenCapture
Version: 1.0.0
"""

import pyautogui
import time
import os
import sys
import json
import threading
import subprocess
import hashlib
from datetime import datetime

import psutil
import pystray
import requests
from PIL import Image, ImageDraw
import tkinter as tk
from tkinter import messagebox

# ===== VERSION =====
APP_VERSION = "1.0.0"

# ===== GITHUB CONFIG =====
# IMPORTANT: Replace with your actual GitHub username and repo name before publishing.
GITHUB_USER = "YOUR_USERNAME"
GITHUB_REPO = "ScreenCapture"
GITHUB_BRANCH = "main"
RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/{GITHUB_BRANCH}"
VERSION_URL = f"{RAW_BASE}/version.json"
SCRIPT_URL = f"{RAW_BASE}/screen_capture.py"

# ===== PATHS =====
# APP_DIR resolves correctly whether running as .py or compiled .exe
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(APP_DIR, "config.json")
LOG_FILE = os.path.join(APP_DIR, "screencapture.log")

# ===== OPTIONAL: Windows toast notifications =====
try:
    from win10toast import ToastNotifier
    toaster = ToastNotifier()
    NOTIFY_AVAILABLE = True
except ImportError:
    NOTIFY_AVAILABLE = False

# ===== GLOBAL STATE =====
running = True
paused = False

# ===== DEFAULT CONFIG =====
DEFAULT_CONFIG = {
    "screenshot_interval": 25,   # Minutes between each scheduled screenshot
    "retry_interval": 2,         # Minutes to wait before re-prompting after "No"
    "screenshot_delay": 1.5,     # Seconds to wait before snapping (lets dialogs close)
    "mode": "CONFIRM",           # "AUTO" = silent, "CONFIRM" = ask user first
    "auto_update": True          # Check GitHub for updates on startup
}


# ===== LOGGING =====
def log(level, msg):
    """Write a timestamped log entry to screencapture.log and console."""
    entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [{level}] {msg}"
    print(entry)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass


# ===== SINGLE INSTANCE CHECK =====
def is_already_running():
    """
    Prevent duplicate instances.
    Iterates all running processes and checks if another copy of this script is active.
    """
    current_pid = os.getpid()
    current_script = os.path.basename(__file__ if not getattr(sys, 'frozen', False) else sys.executable)

    for proc in psutil.process_iter(['pid', 'cmdline', 'name']):
        try:
            if proc.info['pid'] == current_pid:
                continue
            # For .exe builds, match by executable name
            if getattr(sys, 'frozen', False):
                if proc.info['name'] and current_script.lower() in proc.info['name'].lower():
                    return True
            else:
                cmdline = proc.info['cmdline'] or []
                if len(cmdline) > 1 and current_script in cmdline[1]:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False


# ===== CONFIG =====
def load_config():
    """Load settings from config.json, filling missing keys from defaults."""
    config = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config.update(json.load(f))
        except Exception as e:
            log("WARN", f"Could not read config.json: {e}")
    return config


def save_config(cfg):
    """Persist current settings to config.json."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4)
    except Exception as e:
        log("ERROR", f"Could not save config: {e}")


# ===== AUTO-UPDATER =====
def check_for_update():
    """
    Contacts GitHub to check if a newer version is available.
    Compares the remote version.json against APP_VERSION.
    If an update is found, downloads the new script and relaunches.
    This only applies when running as a .py script (not a compiled .exe).
    For .exe distributions, users re-download the latest release from GitHub.
    """
    cfg = load_config()
    if not cfg.get("auto_update", True):
        return

    try:
        log("INFO", f"Checking for updates... (current: v{APP_VERSION})")
        resp = requests.get(VERSION_URL, timeout=10)
        resp.raise_for_status()
        remote = resp.json()
        remote_version = remote.get("version", APP_VERSION)

        if remote_version != APP_VERSION:
            log("INFO", f"Update available: v{remote_version}")
            notify(f"Updating to v{remote_version}...")

            # Download new script
            new_script = requests.get(SCRIPT_URL, timeout=15).text
            script_path = os.path.abspath(__file__)

            # Write updated script alongside current one, then replace
            tmp_path = script_path + ".new"
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(new_script)

            # Verify the download isn't empty
            if os.path.getsize(tmp_path) > 100:
                os.replace(tmp_path, script_path)
                log("INFO", "Update applied. Relaunching...")
                subprocess.Popen([sys.executable, script_path])
                os._exit(0)
            else:
                os.remove(tmp_path)
                log("WARN", "Update download was empty — skipping.")
        else:
            log("INFO", "Already up to date.")

    except requests.exceptions.ConnectionError:
        log("WARN", "No internet connection — skipping update check.")
    except Exception as e:
        log("WARN", f"Update check failed: {e}")


# ===== SCREENSHOT FOLDER =====
def create_daily_folder():
    """
    Returns a date-stamped folder path under ~/Desktop/Screenshots/YYYY-MM-DD/.
    Creates the folder if it doesn't already exist.
    """
    today = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(os.path.expanduser("~"), "Desktop", "Screenshots", today)
    os.makedirs(path, exist_ok=True)
    return path


# ===== NOTIFICATIONS =====
def notify(msg):
    """Show a Windows toast notification, or fall back to console output."""
    if NOTIFY_AVAILABLE:
        try:
            toaster.show_toast("Screen Capture", msg, duration=3, threaded=True)
        except Exception:
            pass
    log("NOTIFY", msg)


# ===== SCREENSHOT ENGINE =====
def take_screenshot(delay_before=1.5):
    """
    Pauses for `delay_before` seconds so any open dialog/tray is fully hidden,
    then captures the full screen and saves it as HH-MM-SS.png in today's folder.
    """
    time.sleep(delay_before)
    folder = create_daily_folder()
    filename = datetime.now().strftime("%H-%M-%S") + ".png"
    path = os.path.join(folder, filename)
    pyautogui.screenshot().save(path)
    log("INFO", f"Screenshot saved: {path}")
    notify(f"Screenshot saved → {filename}")


# ===== CONFIRM DIALOG =====
def ask_confirm():
    """
    Displays a Yes/No dialog to ask permission.
    Returns True (Yes) or False (No/closed).
    Runs in a separate thread to avoid blocking the tray's event loop.
    """
    result_holder = [False]

    def run():
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        result = messagebox.askyesno(
            "Screen Capture",
            "Time to take a screenshot.\n\nProceed?",
            parent=root
        )
        root.destroy()
        result_holder[0] = result

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join()
    return result_holder[0]


# ===== SETTINGS WINDOW =====
def run_settings_window():
    """
    GUI settings panel. Launched as a subprocess so it doesn't block the tray.
    Allows editing: interval, retry interval, delay, and mode.
    """
    cfg = load_config()
    root = tk.Tk()
    root.title("Screen Capture — Settings")
    root.geometry("340x380")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    pad = {"padx": 12, "pady": 6}

    def labeled_entry(label_text, default_value):
        tk.Label(root, text=label_text, anchor="w").pack(fill="x", **pad)
        entry = tk.Entry(root, font=("Segoe UI", 10))
        entry.insert(0, str(default_value))
        entry.pack(fill="x", **pad)
        return entry

    entry_interval = labeled_entry("Screenshot Interval (minutes)", cfg["screenshot_interval"])
    entry_retry    = labeled_entry("Retry Interval if 'No' (minutes)", cfg["retry_interval"])
    entry_delay    = labeled_entry("Screenshot Delay (seconds)", cfg["screenshot_delay"])

    tk.Label(root, text="Mode", anchor="w").pack(fill="x", **pad)
    mode_var = tk.StringVar(value=cfg.get("mode", "CONFIRM"))
    frame = tk.Frame(root)
    frame.pack(fill="x", padx=12)
    tk.Radiobutton(frame, text="AUTO (silent background)", variable=mode_var, value="AUTO").pack(anchor="w")
    tk.Radiobutton(frame, text="CONFIRM (ask before capturing)", variable=mode_var, value="CONFIRM").pack(anchor="w")

    def save():
        try:
            interval = int(entry_interval.get())
            retry    = int(entry_retry.get())
            delay    = float(entry_delay.get())

            if interval < 1:  raise ValueError("Interval must be ≥ 1 minute.")
            if retry < 1:     raise ValueError("Retry interval must be ≥ 1 minute.")
            if delay < 0.5:   raise ValueError("Delay must be ≥ 0.5 seconds.")

            cfg["screenshot_interval"] = interval
            cfg["retry_interval"]      = retry
            cfg["screenshot_delay"]    = delay
            cfg["mode"]                = mode_var.get()

            save_config(cfg)
            messagebox.showinfo("Saved", "Settings saved successfully.\nChanges take effect immediately.")
            root.destroy()

        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    tk.Button(root, text="💾  Save Settings", command=save,
              font=("Segoe UI", 10, "bold"), pady=6).pack(pady=14)

    root.mainloop()


def open_settings():
    """Launch the settings window in a child process."""
    executable = sys.executable if not getattr(sys, 'frozen', False) else sys.executable
    script = [__file__] if not getattr(sys, 'frozen', False) else []
    subprocess.Popen([executable] + script + ["--settings"])


# ===== BACKGROUND WORKER =====
def worker():
    """
    Core scheduling loop (runs in a daemon thread).
    - AUTO mode:    silent screenshot on interval.
    - CONFIRM mode: show dialog; if No, wait retry_interval before asking again.
    Config changes are detected live and reset the timer automatically.
    """
    global paused

    last_config = None
    next_run = time.time()
    pending_retry = False

    while running:
        if paused:
            time.sleep(2)
            continue

        cfg = load_config()
        interval_sec = max(1, cfg["screenshot_interval"]) * 60
        retry_sec    = max(1, cfg["retry_interval"]) * 60
        delay        = max(0.5, cfg["screenshot_delay"])
        mode         = cfg.get("mode", "CONFIRM")

        # Hot-reload: if config changed externally, reset the timer
        if cfg != last_config:
            log("INFO", "Config change detected — resetting schedule.")
            next_run = time.time() + interval_sec
            last_config = cfg.copy()
            pending_retry = False

        if time.time() >= next_run:
            log("INFO", f"Timer fired — Mode: {mode}")

            try:
                if mode == "AUTO":
                    take_screenshot(delay_before=delay)
                    next_run = time.time() + interval_sec
                    pending_retry = False

                elif mode == "CONFIRM":
                    confirmed = ask_confirm()

                    if confirmed:
                        take_screenshot(delay_before=delay + 1.0)
                        next_run = time.time() + interval_sec
                        pending_retry = False
                    else:
                        notify("Screenshot skipped. Will remind you again shortly.")
                        log("INFO", f"User declined. Retrying in {cfg['retry_interval']} min.")
                        next_run = time.time() + retry_sec
                        pending_retry = True

            except Exception as e:
                log("ERROR", f"Worker exception: {e}")
                next_run = time.time() + interval_sec

        time.sleep(1)


# ===== TRAY ICON =====
def create_tray_icon_image():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, 62, 62), fill=(30, 120, 255, 255))
    d.ellipse((16, 16, 48, 48), fill=(255, 255, 255, 230))
    d.ellipse((24, 24, 40, 40), fill=(30, 120, 255, 255))
    return img


def tray_screenshot_now(icon, item):
    cfg = load_config()
    if cfg.get("mode") == "CONFIRM":
        if ask_confirm():
            take_screenshot(delay_before=cfg["screenshot_delay"] + 1.0)
        else:
            notify("Screenshot cancelled.")
    else:
        take_screenshot(delay_before=cfg["screenshot_delay"])


def set_mode(new_mode):
    cfg = load_config()
    cfg["mode"] = new_mode
    save_config(cfg)
    notify(f"Mode changed to: {new_mode}")


def tray_pause(icon, item):
    global paused
    paused = True
    notify("Paused — no screenshots will be taken.")


def tray_resume(icon, item):
    global paused
    paused = False
    notify("Resumed — screenshot schedule is active.")


def tray_open_folder(icon, item):
    folder = create_daily_folder()
    subprocess.Popen(["explorer", folder])


def tray_exit(icon, item):
    global running
    running = False
    icon.stop()
    os._exit(0)


def run_tray():
    icon = pystray.Icon("ScreenCapture")
    icon.icon = create_tray_icon_image()
    icon.title = f"Screen Capture v{APP_VERSION}"
    icon.menu = pystray.Menu(
        pystray.MenuItem("📸  Take Screenshot Now", tray_screenshot_now),
        pystray.MenuItem("📂  Open Screenshots Folder", tray_open_folder),
        pystray.MenuItem("⚙️  Settings", lambda i, item: open_settings()),
        pystray.MenuItem("Mode", pystray.Menu(
            pystray.MenuItem("AUTO (Silent)", lambda i, item: set_mode("AUTO")),
            pystray.MenuItem("CONFIRM (Ask Me)", lambda i, item: set_mode("CONFIRM")),
        )),
        pystray.MenuItem("⏸  Pause", tray_pause),
        pystray.MenuItem("▶  Resume", tray_resume),
        pystray.MenuItem("❌  Exit", tray_exit),
    )
    icon.run_detached()
    return icon


# ===== ENTRY POINT =====
def main():
    if "--settings" in sys.argv:
        run_settings_window()
        return

    if is_already_running():
        log("WARN", "Duplicate instance detected — exiting.")
        sys.exit(0)

    log("INFO", f"Screen Capture v{APP_VERSION} started. PID={os.getpid()}")

    # Check for updates before starting (non-blocking)
    threading.Thread(target=check_for_update, daemon=True).start()

    run_tray()
    threading.Thread(target=worker, daemon=True).start()
    notify(f"Screen Capture v{APP_VERSION} is running in the background.")

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
