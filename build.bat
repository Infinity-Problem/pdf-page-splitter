@echo off
REM build.bat — package the app as a single Windows .exe using PyInstaller.
REM Run on Windows (cmd.exe or PowerShell). Produces dist\PDF Page Splitter.exe.

setlocal enableextensions enabledelayedexpansion

set DIR=%~dp0
cd /d "%DIR%"

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: python not found on PATH.
    echo Install Python 3.10 or newer from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

if not exist .venv (
    echo Creating virtual environment ^(one-time^)...
    python -m venv .venv
)

echo Installing build dependencies...
".venv\Scripts\pip.exe" install -q --upgrade pip
".venv\Scripts\pip.exe" install -q pypdf tkinterdnd2 pyinstaller

if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist
del *.spec 2>nul

echo Building bundle...
".venv\Scripts\pyinstaller.exe" ^
    --onefile ^
    --windowed ^
    --name "PDF Page Splitter" ^
    --collect-all tkinterdnd2 ^
    split.py

echo.
echo Build complete. Output:
dir dist
echo.
echo Drag PDFs onto the .exe icon to open them with this app.
echo.
pause
