@echo off
REM 🛡️ NetzDefender AI - Desktop App Build Script
REM 🔒 Entwickelt von Cedric Lauterbach - 2025

echo.
echo ============================================================
echo [NETZDEFENDER AI] Desktop App Build Script
echo [CEDRIC LAUTERBACH] 2025
echo ============================================================
echo.

REM Prüfe ob Node.js installiert ist
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js ist nicht installiert!
    echo [INFO] Bitte installiere Node.js von https://nodejs.org
    pause
    exit /b 1
)

echo [INFO] Node.js Version:
node --version

REM Prüfe ob npm installiert ist
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm ist nicht verfügbar!
    pause
    exit /b 1
)

echo [INFO] npm Version:
npm --version
echo.

REM Installiere Dependencies
echo [INSTALL] Installiere Abhängigkeiten...
call npm install
if errorlevel 1 (
    echo [ERROR] Installation fehlgeschlagen!
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Abhängigkeiten erfolgreich installiert!
echo.

REM Baue die App für Windows
echo [BUILD] Baue Desktop-App für Windows...
call npm run build-win
if errorlevel 1 (
    echo [ERROR] Build fehlgeschlagen!
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Desktop-App erfolgreich erstellt!
echo [INFO] Die installierbare .exe Datei findest du im 'dist' Ordner
echo.

REM Öffne dist Ordner
if exist "dist" (
    echo [INFO] Öffne dist Ordner...
    explorer dist
)

echo.
echo [COMPLETE] Build-Prozess abgeschlossen!
echo [DOWNLOAD] Deine App ist bereit zum Installieren!
echo.
pause
