@echo off
REM 🛡️ NetzDefender AI - Quick Start
REM 🔒 Entwickelt von Cedric Lauterbach - 2025

echo.
echo ============================================================
echo [NETZDEFENDER AI] Universal Launcher
echo [CEDRIC LAUTERBACH] 2025
echo ============================================================
echo.

REM Python-Check
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python ist nicht installiert!
    echo [INFO] Installiere Python von https://python.org
    pause
    exit /b 1
)

echo [OK] Python gefunden
echo [START] Starte NetzDefender AI Universal Launcher...
echo.

REM Starte den Universal Launcher
python NetzDefender_Launcher.py

pause
