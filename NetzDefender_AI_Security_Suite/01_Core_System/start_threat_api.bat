@echo off
echo ========================================
echo NetzDefender AI - Threat Intelligence API
echo ========================================
echo.

echo [1/3] Pruefe Python-Installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python ist nicht installiert oder nicht im PATH!
    echo Bitte installieren Sie Python 3.8+ von https://python.org
    pause
    exit /b 1
)
echo ✓ Python gefunden

echo.
echo [2/3] Pruefe Abhaengigkeiten...
python -c "import flask, flask_cors" >nul 2>&1
if errorlevel 1 (
    echo WARNUNG: Flask-Abhaengigkeiten fehlen
    echo Installiere Flask...
    pip install flask flask-cors
    if errorlevel 1 (
        echo FEHLER: Flask-Installation fehlgeschlagen
        pause
        exit /b 1
    )
)
echo ✓ Flask-Abhaengigkeiten verfuegbar

echo.
echo [3/3] Starte Threat Intelligence API...
echo.
echo 🚀 API wird auf Port 5001 gestartet...
echo 📍 Health Check: http://localhost:5001/health
echo 🔍 MITRE Techniken: http://localhost:5001/api/mitre/techniques
echo 📊 Statistiken: http://localhost:5001/api/statistics/attacks
echo.
echo Druecke STRG+C zum Beenden
echo.

python start_threat_api_simple.py

echo.
echo API beendet.
pause
