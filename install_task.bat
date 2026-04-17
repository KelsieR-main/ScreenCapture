@echo off
:: ============================================================
::  ScreenCapture - Task Scheduler Installer
::  Run this ONCE as Administrator on each workstation.
::  It auto-detects the current user and .exe location.
:: ============================================================

:: --- Require Administrator ---
net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Please right-click this file and select "Run as administrator".
    pause
    exit /b 1
)

:: --- Detect paths dynamically ---
set "SCRIPT_DIR=%~dp0"
set "EXE_PATH=%SCRIPT_DIR%ScreenCapture.exe"
set "XML_PATH=%SCRIPT_DIR%task_schedule.xml"
set "TASK_NAME=ScreenCapture_AutoStart"

:: --- Verify the exe exists ---
if not exist "%EXE_PATH%" (
    echo [ERROR] ScreenCapture.exe not found in: %SCRIPT_DIR%
    echo         Make sure install_task.bat is in the same folder as ScreenCapture.exe
    pause
    exit /b 1
)

:: --- Inject the current user and exe path into the XML, then register ---
echo [INFO] Registering Task Scheduler task for user: %USERNAME%
echo [INFO] EXE path: %EXE_PATH%

:: Use PowerShell to patch the XML with real paths and register the task
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$xml = Get-Content '%XML_PATH%' -Raw; ^
     $xml = $xml -replace 'PLACEHOLDER_EXE', '%EXE_PATH%'.Replace('\','\\'); ^
     $xml = $xml -replace 'PLACEHOLDER_USER', '%USERDOMAIN%\%USERNAME%'; ^
     $tmp = [System.IO.Path]::GetTempFileName() + '.xml'; ^
     $xml | Set-Content $tmp -Encoding UTF8; ^
     schtasks /Delete /TN '%TASK_NAME%' /F 2>$null; ^
     schtasks /Create /TN '%TASK_NAME%' /XML $tmp /RU '%USERDOMAIN%\%USERNAME%'; ^
     Remove-Item $tmp"

if %errorLevel% EQU 0 (
    echo.
    echo [SUCCESS] Task "%TASK_NAME%" registered successfully.
    echo           ScreenCapture will now start automatically on:
    echo             - User logon
    echo             - Workstation unlock
    echo             - Resume from sleep/hibernate
    echo.
) else (
    echo [ERROR] Task registration failed. Check the output above for details.
)

pause
