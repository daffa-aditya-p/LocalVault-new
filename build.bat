@echo off
chcp 65001 >nul 2>&1
REM ========================================================
REM  LocalVault - Professional Build Script
REM  Creates a clean, Windows-Defender-friendly distribution
REM ========================================================
setlocal enabledelayedexpansion

echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║   LocalVault v1.0.0 - Build System          ║
echo  ║   Creating Windows distribution...           ║
echo  ╚══════════════════════════════════════════════╝
echo.

REM ─── Check Python ───────────────────────────────────
echo [1/6] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo   [ERROR] Python not found in PATH!
    echo   Install Python 3.10+ from https://python.org
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo   OK: %%v

REM ─── Check/Install PyInstaller ──────────────────────
echo.
echo [2/6] Checking PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo   Installing PyInstaller...
    pip install pyinstaller --quiet
)
for /f "tokens=2 delims=: " %%v in ('pip show pyinstaller 2^>nul ^| findstr /i "Version"') do echo   OK: PyInstaller %%v

REM ─── Check dependencies ────────────────────────────
echo.
echo [3/6] Checking dependencies...
pip show PySide6 >nul 2>&1
if errorlevel 1 (
    echo   Installing dependencies from requirements.txt...
    pip install -r requirements.txt --quiet
)
pip show cryptography >nul 2>&1
if errorlevel 1 (
    pip install -r requirements.txt --quiet
)
echo   OK: All dependencies satisfied

REM ─── Generate icon if needed ────────────────────────
echo.
echo [4/6] Preparing resources...
if not exist icon.ico (
    echo   Generating application icon...
    python generate_icon.py
)
if exist icon.ico (
    echo   OK: icon.ico
) else (
    echo   WARN: icon.ico not found, building without icon
)
if exist version_info.txt (
    echo   OK: version_info.txt
) else (
    echo   WARN: version_info.txt not found
)

REM ─── Clean old builds ──────────────────────────────
echo.
echo [5/6] Cleaning previous builds...
if exist build rmdir /s /q build >nul 2>&1
if exist dist rmdir /s /q dist >nul 2>&1
echo   OK: Clean

REM ─── Build ─────────────────────────────────────────
echo.
echo [6/6] Building LocalVault...
echo   Mode:    one-dir (anti-virus friendly)
echo   UPX:     disabled (prevents AV false positives)
echo   Console: disabled (windowed app)
echo   Icon:    icon.ico
echo   Version: version_info.txt
echo.
echo   This may take 3-8 minutes...
echo.

pyinstaller LocalVault.spec --clean --noconfirm 2>&1

if errorlevel 1 (
    echo.
    echo   [ERROR] Build failed! Check messages above.
    pause
    exit /b 1
)

REM ─── Verify ────────────────────────────────────────
echo.
if not exist "dist\LocalVault\LocalVault.exe" (
    echo [ERROR] LocalVault.exe not found!
    pause
    exit /b 1
)

REM Get file size
for %%A in ("dist\LocalVault\LocalVault.exe") do set "exesize=%%~zA"
set /a exesizeMB=!exesize! / 1048576

REM Count total files in dist
set filecount=0
for /r "dist\LocalVault" %%F in (*) do set /a filecount+=1

REM Get total folder size
set totalsize=0
for /r "dist\LocalVault" %%F in (*) do set /a totalsize+=%%~zF 2>nul
set /a totalMB=!totalsize! / 1048576

echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║         BUILD SUCCESSFUL!                    ║
echo  ╚══════════════════════════════════════════════╝
echo.
echo   Executable:  dist\LocalVault\LocalVault.exe
echo   EXE size:    !exesizeMB! MB
echo   Total files: !filecount!
echo   Total size:  ~!totalMB! MB
echo.
echo  ─────────────────────────────────────────────────
echo   HOW TO DISTRIBUTE:
echo.
echo   1. Copy the entire  dist\LocalVault\  folder
echo   2. ZIP it as  LocalVault_v1.0.0.zip
echo   3. Share the ZIP — users just run LocalVault.exe
echo.
echo   NOTE: The folder must stay intact. All DLLs in
echo   the folder are required for the app to run.
echo  ─────────────────────────────────────────────────
echo.
echo   WHY ONE-DIR (not single .exe)?
echo   - Single-file EXEs extract to %%TEMP%% at runtime
echo   - Windows Defender flags that as suspicious
echo   - One-dir runs directly = no AV false positives
echo  ─────────────────────────────────────────────────
echo.

pause
