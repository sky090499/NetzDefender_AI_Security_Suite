@echo off
echo 🚀 Starte NetzDefender AI Admin Dashboard...
echo.

:: Prüfe, ob Python installiert ist
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ❌ Python ist nicht installiert oder nicht im PATH.
    echo Bitte installieren Sie Python 3.8 oder höher von https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Prüfe, ob virtuelle Umgebung existiert, sonst erstelle sie
if not exist "venv\" (
    echo 🔄 Erstelle virtuelle Umgebung...
    python -m venv venv
    if %ERRORLEVEL% neq 0 (
        echo ❌ Konnte virtuelle Umgebung nicht erstellen.
        pause
        exit /b 1
    )
)

:: Aktiviere virtuelle Umgebung
call venv\Scripts\activate
if %ERRORLEVEL% neq 0 (
    echo ❌ Konnte virtuelle Umgebung nicht aktivieren.
    pause
    exit /b 1
)

:: Installiere Abhängigkeiten, wenn requirements.txt existiert
if exist "requirements.txt" (
    echo 📦 Installiere Abhängigkeiten...
    pip install -r requirements.txt
    if %ERRORLEVEL% neq 0 (
        echo ⚠️ Konnte nicht alle Abhängigkeiten installieren. Fahre trotzdem fort...
    )
) else (
    echo ⚠️ requirements.txt nicht gefunden. Fahre ohne Abhängigkeitsinstallation fort...
)

:: Prüfe, ob .env existiert, sonst kopiere .env.example
if not exist ".env" (
    if exist ".env.example" (
        echo 🔧 Erstelle .env aus .env.example...
        copy .env.example .env
        echo ℹ️ Bitte passen Sie die .env Datei an Ihre Bedürfnisse an.
    ) else (
        echo ℹ️ Keine .env oder .env.example Datei gefunden. Verwende Standardwerte.
    )
)

echo.
echo 🚀 Starte Admin Dashboard...
echo 🔗 Öffne http://localhost:5000 in Ihrem Browser
echo 📌 Drücken Sie STRG+C zum Beenden
echo.

:: Starte die Anwendung
python app.py

:: Bei Fehlern anhalten
if %ERRORLEVEL% neq 0 (
    echo.
    echo ❌ Das Admin Dashboard konnte nicht gestartet werden.
    pause
    exit /b 1
)

exit /b 0
