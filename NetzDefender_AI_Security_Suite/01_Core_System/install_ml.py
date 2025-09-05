#!/usr/bin/env python3
# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
ML-Dependencies Installer für NetzDefender AI
Installiert automatisch alle benötigten ML-Bibliotheken
"""

import sys
import subprocess
import importlib
import os
from pathlib import Path

def check_python_version():
    """Überprüft die Python-Version."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ erforderlich!")
        print(f"Aktuelle Version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} gefunden")
    return True

def run_command(command, description):
    """Führt einen Befehl aus."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} erfolgreich")
            return True
        else:
            print(f"❌ {description} fehlgeschlagen:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Fehler bei {description}: {e}")
        return False

def install_with_pip(packages, use_binary=True):
    """Installiert Pakete mit pip."""
    if use_binary:
        command = f"python -m pip install --only-binary=all {packages}"
    else:
        command = f"python -m pip install {packages}"
    
    return run_command(command, f"pip install {packages}")

def install_with_conda(packages):
    """Installiert Pakete mit conda."""
    command = f"conda install -c conda-forge {packages} -y"
    return run_command(command, f"conda install {packages}")

def check_ml_availability():
    """Überprüft, ob ML-Bibliotheken verfügbar sind."""
    ml_packages = ['sklearn', 'numpy', 'pandas']
    available = []
    missing = []
    
    for package in ml_packages:
        try:
            importlib.import_module(package)
            available.append(package)
        except ImportError:
            missing.append(package)
    
    return available, missing

def main():
    """Hauptfunktion."""
    print("=" * 60)
    print("NetzDefender AI - ML-Dependencies Installation")
    print("=" * 60)
    
    # Python-Version prüfen
    if not check_python_version():
        sys.exit(1)
    
    # pip aktualisieren
    run_command("python -m pip install --upgrade pip", "pip aktualisieren")
    
    # Aktuelle ML-Verfügbarkeit prüfen
    print("\n📊 Aktuelle ML-Bibliotheken:")
    available, missing = check_ml_availability()
    
    if available:
        print(f"✅ Verfügbar: {', '.join(available)}")
    if missing:
        print(f"❌ Fehlend: {', '.join(missing)}")
    
    if not missing:
        print("\n🎉 Alle ML-Bibliotheken sind bereits verfügbar!")
        return
    
    print(f"\n🚀 Installiere fehlende ML-Bibliotheken...")
    
    # Versuche pip-Installation mit vorkompilierten Paketen
    print("\n[1/3] Versuche pip-Installation mit vorkompilierten Paketen...")
    packages = "scikit-learn==1.3.2 numpy==1.24.3 pandas==2.0.3"
    
    if install_with_pip(packages, use_binary=True):
        print("✅ pip-Installation erfolgreich!")
    else:
        print("⚠️  pip-Installation fehlgeschlagen, versuche alternative Versionen...")
        
        if install_with_pip("scikit-learn numpy pandas", use_binary=True):
            print("✅ Alternative pip-Installation erfolgreich!")
        else:
            print("⚠️  Alternative pip-Installation fehlgeschlagen, versuche conda...")
            
            # Versuche conda-Installation
            print("\n[2/3] Versuche conda-Installation...")
            if install_with_conda("scikit-learn numpy pandas"):
                print("✅ conda-Installation erfolgreich!")
            else:
                print("❌ conda-Installation fehlgeschlagen")
                
                # Letzter Versuch: pip ohne Binary-Beschränkung
                print("\n[3/3] Letzter Versuch: pip ohne Binary-Beschränkung...")
                if install_with_pip("scikit-learn numpy pandas", use_binary=False):
                    print("✅ pip-Installation ohne Binary-Beschränkung erfolgreich!")
                else:
                    print("❌ Alle Installationsversuche fehlgeschlagen")
    
    # Finale Überprüfung
    print("\n🔍 Finale Überprüfung der ML-Bibliotheken...")
    available, missing = check_ml_availability()
    
    if not missing:
        print("🎉 Alle ML-Bibliotheken erfolgreich installiert!")
        print("✅ Das System startet mit vollständiger ML-Funktionalität")
    else:
        print("⚠️  Nicht alle ML-Bibliotheken verfügbar:")
        print(f"   Fehlend: {', '.join(missing)}")
        print("\n💡 Das System funktioniert trotzdem mit dem Fallback-ML-System")
        print("   Empfohlene Lösungen:")
        print("   1. Visual Studio Build Tools installieren")
        print("   2. Anaconda/Miniconda verwenden")
        print("   3. Docker verwenden")
    
    print("\n" + "=" * 60)
    print("Installation abgeschlossen!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Installation durch Benutzer abgebrochen")
    except Exception as e:
        print(f"\n❌ Unerwarteter Fehler: {e}")
    
    input("\nDrücken Sie Enter zum Beenden...")
