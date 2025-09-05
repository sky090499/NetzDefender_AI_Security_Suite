@echo off
chcp 65001 >nul
echo.
echo ========================================
echo 🛡️ NetzDefender AI - Incident Response API
echo ========================================
echo.
echo Starte Incident Response API...
echo.
echo Port: 5002
echo URL: http://localhost:5002
echo.
echo Druecke STRG+C zum Beenden
echo.

cd /d "%~dp0"

python start_incident_response_api.py

echo.
pause
