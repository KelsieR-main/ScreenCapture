@echo off
:: ════════════════════════════════════════════════════════════════════════════
::  ScreenCapture_Bot — Task Scheduler Remover
::  Right-click → Run as administrator
:: ════════════════════════════════════════════════════════════════════════════

net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo  [ERROR] Please right-click and select "Run as administrator".
    pause
    exit /b 1
)

set "TASK_NAME=ScreenCapture_Bot"

echo.
echo  [INFO] Removing task: %TASK_NAME%

:: Kill the running process first (graceful)
taskkill /IM "ScreenCapture.exe" /F >nul 2>&1

:: Delete the scheduled task
schtasks /Delete /TN "%TASK_NAME%" /F >nul 2>&1

if %errorLevel% EQU 0 (
    echo  [OK] Task "%TASK_NAME%" removed successfully.
) else (
    echo  [INFO] Task was not found or already removed.
)

echo.
echo  ScreenCapture will no longer start automatically.
echo  You can still run ScreenCapture.exe manually at any time.
echo.
pause
