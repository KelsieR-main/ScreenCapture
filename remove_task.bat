@echo off
:: ============================================================
::  ScreenCapture - Task Scheduler Remover
::  Run as Administrator to unregister the auto-start task.
:: ============================================================

net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Please right-click and select "Run as administrator".
    pause
    exit /b 1
)

set "TASK_NAME=ScreenCapture_AutoStart"

schtasks /Delete /TN "%TASK_NAME%" /F

if %errorLevel% EQU 0 (
    echo [SUCCESS] Task "%TASK_NAME%" removed.
) else (
    echo [INFO] Task was not found or already removed.
)

pause
