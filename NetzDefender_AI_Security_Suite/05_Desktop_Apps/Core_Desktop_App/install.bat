@echo off
REM 🛡️ NetzDefender AI - Quick Install Script
REM 🔒 Entwickelt von Cedric Lauterbach - 2025

echo.
echo ============================================================
echo [NETZDEFENDER AI] Quick Install Script
echo [CEDRIC LAUTERBACH] 2025
echo ============================================================
echo.

REM Prüfe ob Node.js installiert ist
node --version >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] Node.js wird installiert...
    echo [INFO] Lade Node.js herunter...
    
    REM Download Node.js (vereinfacht - in echter App würde man winget oder chocolatey verwenden)
    echo [INFO] Bitte installiere Node.js manuell von https://nodejs.org
    echo [INFO] Dann führe dieses Script erneut aus.
    pause
    exit /b 1
)

echo [OK] Node.js ist installiert: 
node --version
echo.

REM Installiere Dependencies schnell
echo [INSTALL] Installiere App-Dependencies...
call npm install --production
if errorlevel 1 (
    echo [ERROR] Installation fehlgeschlagen!
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Installation abgeschlossen!
echo.

REM Starte die App
echo [START] Starte NetzDefender AI Desktop App...
call npm start

pause
