@echo off
REM 🛡️ NetzDefender AI - Schnell-Installation aller Versionen
REM 🔒 Entwickelt von Cedric Lauterbach - 2025

echo.
echo ============================================================
echo [NETZDEFENDER AI] Kommerzielle Versionen - Quick Install
echo [CEDRIC LAUTERBACH] 2025
echo ============================================================
echo.

echo Welche Version möchten Sie installieren?
echo.
echo [1] HOME Edition      - 29€/Jahr (Privatpersonen)
echo [2] BUSINESS Edition  - 199€/Monat (KMU)  
echo [3] ENTERPRISE Edition - 999€/Monat (Konzerne)
echo [4] Alle Versionen installieren
echo [0] Abbrechen
echo.

set /p choice="Ihre Wahl (0-4): "

if "%choice%"=="1" goto install_home
if "%choice%"=="2" goto install_business  
if "%choice%"=="3" goto install_enterprise
if "%choice%"=="4" goto install_all
if "%choice%"=="0" goto exit
goto invalid

:install_home
echo.
echo [INSTALL] Installiere NetzDefender AI HOME Edition...
cd NetzDefender_HOME
call install_home.bat
goto end

:install_business
echo.
echo [INSTALL] Installiere NetzDefender AI BUSINESS Edition...
cd NetzDefender_BUSINESS
call install_business.bat
goto end

:install_enterprise
echo.
echo [INSTALL] Installiere NetzDefender AI ENTERPRISE Edition...
cd NetzDefender_ENTERPRISE
call install_enterprise.bat
goto end

:install_all
echo.
echo [INSTALL] Installiere ALLE NetzDefender AI Versionen...
echo.
echo [1/3] HOME Edition...
cd NetzDefender_HOME
call install_home.bat
cd ..
echo.
echo [2/3] BUSINESS Edition...
cd NetzDefender_BUSINESS
call install_business.bat
cd ..
echo.
echo [3/3] ENTERPRISE Edition...
cd NetzDefender_ENTERPRISE
call install_enterprise.bat
cd ..
echo.
echo [SUCCESS] Alle Versionen erfolgreich installiert!
goto end

:invalid
echo [ERROR] Ungültige Auswahl!
pause
goto exit

:end
echo.
echo [COMPLETE] Installation abgeschlossen!
echo [INFO] Ihre NetzDefender AI Versionen sind bereit!
echo.
pause

:exit
echo Auf Wiedersehen!
pause
