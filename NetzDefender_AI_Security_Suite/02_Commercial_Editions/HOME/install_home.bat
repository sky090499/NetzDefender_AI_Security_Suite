@echo off
REM 🛡️ NetzDefender AI HOME Edition - Installation
REM 🔒 Entwickelt von Cedric Lauterbach - 2025
REM 💰 Lizenz: HOME (29€/Jahr oder 99€ Einmalzahlung)

echo.
echo ============================================================
echo [NETZDEFENDER AI] HOME Edition Installation
echo [FÜR PRIVATPERSONEN] Bis 10 Geräte - 29€/Jahr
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

echo [OK] Python gefunden:
python --version
echo.

REM Kopiere Basis-System
echo [COPY] Kopiere NetzDefender AI Basis-System...
xcopy /E /I /Y "..\..\Netzwerk Ki\*" "." >nul 2>&1

REM Überschreibe mit HOME-Konfiguration
echo [CONFIG] Konfiguriere HOME Edition...
copy /Y "config\settings.py" "config\settings.py" >nul

REM Installiere Dependencies (reduziert für HOME)
echo [INSTALL] Installiere HOME Dependencies...
pip install flask psutil colorama requests sqlite3 >nul 2>&1

REM Erstelle HOME-spezifische Ordner
echo [SETUP] Erstelle HOME-Verzeichnisse...
mkdir data >nul 2>&1
mkdir logs >nul 2>&1
mkdir models >nul 2>&1

REM Lizenz-Aktivierung
echo.
echo [LIZENZ] NetzDefender AI HOME Edition
echo Bitte aktivieren Sie Ihre Lizenz:
echo.
set /p license_key="Lizenz-Schlüssel eingeben: "
set /p customer_name="Ihr Name: "
set /p customer_email="Ihre E-Mail: "

REM Speichere Lizenz-Info
echo {"license_key": "%license_key%", "edition": "HOME", "customer": "%customer_name%", "email": "%customer_email%"} > license.json

echo.
echo [SUCCESS] NetzDefender AI HOME Edition installiert!
echo.
echo [FEATURES] Ihre HOME Edition bietet:
echo   * Überwachung von bis zu 10 Geräten
echo   * KI-basierte Angriffserkennung (Basic)
echo   * Real-time Benachrichtigungen
echo   * Desktop-Dashboard
echo   * Automatische Updates
echo.
echo [START] Starte NetzDefender AI...
python main.py --edition=home

pause
