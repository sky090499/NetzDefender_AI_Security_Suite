@echo off
title NetzDefender AI Security Suite - Organized Version
color 0A

echo.
echo ========================================
echo   NetzDefender AI Security Suite
echo   Organized Project Structure
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo Python found! Starting NetzDefender Launcher...
echo.

cd /d "%~dp0"
python NetzDefender_Launcher.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start NetzDefender
    echo Check the logs for more information
    pause
)

echo.
echo NetzDefender AI stopped.
pause
