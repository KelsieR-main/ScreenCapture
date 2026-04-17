@echo off
:: ============================================================
::  ScreenCapture - EXE Builder
::  Run this from your development machine to build ScreenCapture.exe
::  Requires Python + PyInstaller: pip install pyinstaller
:: ============================================================

echo [INFO] Installing / updating dependencies...
pip install -r requirements.txt --quiet

echo [INFO] Building ScreenCapture.exe with PyInstaller...

pyinstaller ^
    --onefile ^
    --windowed ^
    --name "ScreenCapture" ^
    --icon "assets\icon.ico" ^
    --add-data "version.json;." ^
    screen_capture.py

if %errorLevel% EQU 0 (
    echo.
    echo [SUCCESS] Build complete!
    echo           Output: dist\ScreenCapture.exe
    echo.
    echo [INFO] Package the following files for distribution:
    echo   - dist\ScreenCapture.exe
    echo   - install_task.bat
    echo   - remove_task.bat
    echo   - task_schedule.xml
    echo.
) else (
    echo [ERROR] Build failed. Check the output above.
)

pause
