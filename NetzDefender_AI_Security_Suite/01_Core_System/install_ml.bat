@echo off
echo ========================================
echo NetzDefender AI - ML-Dependencies Installation
echo ========================================
echo.

echo [1/4] Pruefe Python-Installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python ist nicht installiert oder nicht im PATH!
    echo Bitte installieren Sie Python 3.8+ von https://python.org
    pause
    exit /b 1
)
echo ✓ Python gefunden

echo.
echo [2/4] Aktualisiere pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo WARNUNG: pip-Update fehlgeschlagen, verwende bestehende Version
)

echo.
echo [3/4] Installiere ML-Bibliotheken...
echo Versuche Installation mit vorkompilierten Paketen...

REM Versuche zuerst mit vorkompilierten Paketen
python -m pip install --only-binary=all scikit-learn==1.3.2 numpy==1.24.3 pandas==2.0.3
if errorlevel 1 (
    echo Vorkompilierte Pakete fehlgeschlagen, versuche alternative Versionen...
    python -m pip install --only-binary=all scikit-learn numpy pandas
    if errorlevel 1 (
        echo Alternative Versionen fehlgeschlagen, versuche conda...
        echo.
        echo [INFO] Versuche conda-Installation...
        conda install -c conda-forge scikit-learn numpy pandas -y
        if errorlevel 1 (
            echo.
            echo ========================================
            echo ML-Installation fehlgeschlagen!
            echo ========================================
            echo.
            echo Das System funktioniert trotzdem mit dem Fallback-ML-System.
            echo Empfohlene Loesungen:
            echo 1. Installieren Sie Visual Studio Build Tools
            echo 2. Verwenden Sie Anaconda/Miniconda
            echo 3. Verwenden Sie Docker
            echo.
            echo Druecken Sie eine beliebige Taste zum Fortfahren...
            pause >nul
        ) else (
            echo ✓ conda-Installation erfolgreich
        )
    ) else (
        echo ✓ Alternative ML-Bibliotheken installiert
    )
) else (
    echo ✓ ML-Bibliotheken erfolgreich installiert
)

echo.
echo [4/4] Teste ML-Installation...
python -c "import sklearn; import numpy; import pandas; print('✓ Alle ML-Bibliotheken verfuegbar')" 2>nul
if errorlevel 1 (
    echo ⚠️  ML-Bibliotheken nicht vollstaendig verfuegbar
    echo Das System verwendet das Fallback-ML-System
) else (
    echo ✓ ML-System vollstaendig funktionsfaehig
)

echo.
echo ========================================
echo Installation abgeschlossen!
echo ========================================
echo.
echo Das System startet automatisch mit der besten verfuegbaren ML-Implementierung.
echo.
pause
