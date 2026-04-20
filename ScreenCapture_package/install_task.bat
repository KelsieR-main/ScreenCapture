@echo off
:: ════════════════════════════════════════════════════════════════════════════
::  ScreenCapture_Bot — Task Scheduler Installer
::  ════════════════════════════════════════════════════════════════════════════
::  Right-click this file → Run as administrator
::
::  WHAT THIS INSTALLS (matches your Task Scheduler configuration exactly):
::
::  Task name   : ScreenCapture_Bot
::  Triggers    : 4 triggers covering every wake scenario —
::                  • User logon / fresh boot
::                  • Workstation unlock (lock screen → desktop)
::                  • Resume from sleep or hibernate
::                  • System startup / cold boot
::  Action      : Start ScreenCapture.exe from this folder
::  Privileges  : Run with highest privileges
::  Instances   : Do not start a new instance (prevents duplicates)
::  Stop after  : 3 days (matches your Settings tab)
::
::  DYNAMIC: auto-detects the current user, domain, and EXE path.
::           Works on any machine without editing this file.
:: ════════════════════════════════════════════════════════════════════════════
setlocal EnableDelayedExpansion

:: ── REQUIRE ADMINISTRATOR ───────────────────────────────────────────────────
net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo.
    echo  [ERROR] Administrator rights required.
    echo.
    echo  How to fix:
    echo    Right-click install_task.bat
    echo    Select "Run as administrator"
    echo.
    pause
    exit /b 1
)

:: ── DETECT PATHS DYNAMICALLY ────────────────────────────────────────────────
:: %~dp0 = the folder this .bat file is in (always correct regardless of where
::         you double-click it from)
set "SCRIPT_DIR=%~dp0"
:: Remove trailing backslash so path joins work correctly
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

set "EXE_PATH=%SCRIPT_DIR%\ScreenCapture.exe"
set "XML_PATH=%SCRIPT_DIR%\task_schedule.xml"
set "TASK_NAME=ScreenCapture_Bot"
set "FULL_USER=%USERDOMAIN%\%USERNAME%"

:: ── DISPLAY WHAT WAS DETECTED ───────────────────────────────────────────────
echo.
echo  ════════════════════════════════════════════════════════
echo   ScreenCapture_Bot — Task Scheduler Installer
echo  ════════════════════════════════════════════════════════
echo   Folder  : %SCRIPT_DIR%
echo   EXE     : %EXE_PATH%
echo   User    : %FULL_USER%
echo   Task    : %TASK_NAME%
echo  ════════════════════════════════════════════════════════
echo.

:: ── VERIFY REQUIRED FILES EXIST ─────────────────────────────────────────────
if not exist "%EXE_PATH%" (
    echo  [ERROR] ScreenCapture.exe not found at:
    echo          %EXE_PATH%
    echo.
    echo  Make sure install_task.bat is in the SAME folder as ScreenCapture.exe
    echo  Your folder should look like this:
    echo    ScreenCapture\
    echo      ScreenCapture.exe        ^<-- must be here
    echo      install_task.bat         ^<-- this file
    echo      remove_task.bat
    echo      task_schedule.xml
    echo.
    pause
    exit /b 1
)

if not exist "%XML_PATH%" (
    echo  [ERROR] task_schedule.xml not found at:
    echo          %XML_PATH%
    echo  All extracted files must stay in the same folder.
    echo.
    pause
    exit /b 1
)

:: ════════════════════════════════════════════════════════════════════════════
::  STEP 1 — UNBLOCK ALL FILES
::  Files downloaded from the internet get a hidden Zone.Identifier tag.
::  Windows refuses to run them until this tag is removed.
::  This fixes the "Windows cannot access the specified device" error.
:: ════════════════════════════════════════════════════════════════════════════
echo  [1/4] Unblocking downloaded files...

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "Get-ChildItem '%SCRIPT_DIR%' -File | ForEach-Object { " ^
    "    try { Unblock-File $_.FullName -ErrorAction Stop } " ^
    "    catch { Write-Host ('  Skipped: ' + $_.Name) } " ^
    "}"

echo  [OK] Files unblocked.
echo.

:: ════════════════════════════════════════════════════════════════════════════
::  STEP 2 — REMOVE OLD TASK (clean reinstall)
::  Silently delete any previous version of the task so we get a clean install.
:: ════════════════════════════════════════════════════════════════════════════
echo  [2/4] Removing any existing task named "%TASK_NAME%"...
schtasks /Delete /TN "%TASK_NAME%" /F >nul 2>&1
echo  [OK] Old task cleared (or was not present).
echo.

:: ════════════════════════════════════════════════════════════════════════════
::  STEP 3 — PATCH XML AND REGISTER TASK
::  Replaces PLACEHOLDER_USER, PLACEHOLDER_EXE, and PLACEHOLDER_DIR in the
::  XML template with the real values detected above, writes a temp file,
::  registers it with schtasks, then deletes the temp file.
:: ════════════════════════════════════════════════════════════════════════════
echo  [3/4] Registering Task Scheduler task...

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$exePath   = '%EXE_PATH%';" ^
    "$exeDir    = '%SCRIPT_DIR%';" ^
    "$userFull  = '%FULL_USER%';" ^
    "$taskName  = '%TASK_NAME%';" ^
    "$xmlSource = '%XML_PATH%';" ^
    "$tmpXml    = [System.IO.Path]::Combine($env:TEMP, 'sc_task_install.xml');" ^
    "try {" ^
    "    $xml = [System.IO.File]::ReadAllText($xmlSource, [System.Text.Encoding]::UTF8);" ^
    "    $xml = $xml -replace 'PLACEHOLDER_EXE',  $exePath;" ^
    "    $xml = $xml -replace 'PLACEHOLDER_DIR',  $exeDir;" ^
    "    $xml = $xml -replace 'PLACEHOLDER_USER', $userFull;" ^
    "    [System.IO.File]::WriteAllText($tmpXml, $xml, [System.Text.Encoding]::Unicode);" ^
    "    $out = & schtasks /Create /TN $taskName /XML $tmpXml /RU $userFull 2>&1;" ^
    "    Remove-Item $tmpXml -Force -ErrorAction SilentlyContinue;" ^
    "    if ($LASTEXITCODE -eq 0) {" ^
    "        Write-Host '  [OK] Task registered successfully.'" ^
    "    } else {" ^
    "        Write-Host '  [ERROR] schtasks returned an error:';" ^
    "        Write-Host $out;" ^
    "        exit 1" ^
    "    }" ^
    "} catch {" ^
    "    Write-Host ('  [ERROR] ' + $_.Exception.Message);" ^
    "    Remove-Item $tmpXml -Force -ErrorAction SilentlyContinue;" ^
    "    exit 1" ^
    "}"

if %errorLevel% NEQ 0 (
    echo.
    echo  [ERROR] Task registration failed. See output above.
    echo.
    echo  Manual fallback:
    echo    1. Open Task Scheduler
    echo    2. Action ^> Import Task
    echo    3. Select task_schedule.xml
    echo    4. Edit the Action path to point to your ScreenCapture.exe
    echo.
    pause
    exit /b 1
)

echo.

:: ════════════════════════════════════════════════════════════════════════════
::  STEP 4 — LAUNCH THE APP NOW
::  Start it immediately so the user doesn't have to reboot to see it working.
::  The task handles all future starts automatically.
:: ════════════════════════════════════════════════════════════════════════════
echo  [4/4] Launching ScreenCapture now...
start "" "%EXE_PATH%"

:: Wait 3 seconds then confirm it actually started
timeout /t 3 /nobreak >nul
tasklist /FI "IMAGENAME eq ScreenCapture.exe" 2>nul | find /I "ScreenCapture.exe" >nul
if %errorLevel% EQU 0 (
    echo  [OK] ScreenCapture.exe is running.
) else (
    echo  [WARN] ScreenCapture.exe did not appear in Task Manager.
    echo         Check screencapture.log in this folder for errors:
    echo         %SCRIPT_DIR%\screencapture.log
)

:: ── DONE ────────────────────────────────────────────────────────────────────
echo.
echo  ════════════════════════════════════════════════════════
echo   INSTALLATION COMPLETE
echo  ════════════════════════════════════════════════════════
echo.
echo   The app will now start automatically when you:
echo     - Boot up or restart your PC
echo     - Log in to Windows
echo     - Unlock your screen (return from lock screen)
echo     - Wake from sleep or hibernate
echo.
echo   Look for the BLUE CIRCLE icon in your system tray
echo   (bottom-right corner, near the clock).
echo   Click the UP ARROW ^ if you don^'t see it immediately.
echo.
echo   To open the app menu: right-click the blue circle
echo   To REMOVE auto-start: run remove_task.bat as administrator
echo  ════════════════════════════════════════════════════════
echo.
pause
