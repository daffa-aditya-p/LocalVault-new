@echo off
REM ========================================
REM LocalVault - Quick Run Script
REM Runs the application in development mode
REM ========================================

echo.
echo ============================================
echo    LocalVault - Quick Run
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ from https://www.python.org
    pause
    exit /b 1
)

echo [INFO] Python version:
python --version
echo.

REM Check if dependencies are installed
echo [INFO] Checking dependencies...
echo.

pip show PySide6 >nul 2>&1
if errorlevel 1 (
    echo [WARN] PySide6 not found!
    echo Installing dependencies from requirements.txt...
    echo.
    pip install -r requirements.txt
    echo.
)

pip show cryptography >nul 2>&1
if errorlevel 1 (
    echo [WARN] cryptography not found!
    echo Installing dependencies from requirements.txt...
    echo.
    pip install -r requirements.txt
    echo.
)

echo [OK] All dependencies satisfied
echo.
echo ============================================
echo    Starting LocalVault...
echo ============================================
echo.

REM Run the application
python main.py

REM If there's an error, pause to see it
if errorlevel 1 (
    echo.
    echo [ERROR] Application crashed!
    echo Check the error messages above.
    echo.
    pause
)
