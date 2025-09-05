# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Start-Script für Incident Response API
Behandelt Abhängigkeiten und Pfad-Probleme
"""

import sys
import subprocess
from pathlib import Path

def install_dependencies():
    """Installiert benötigte Abhängigkeiten."""
    print("🔧 Prüfe Abhängigkeiten...")
    
    required_packages = ['psutil', 'flask', 'flask-cors']
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} bereits installiert")
        except ImportError:
            print(f"📦 Installiere {package}...")
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                print(f"✅ {package} erfolgreich installiert")
            except subprocess.CalledProcessError:
                print(f"❌ Fehler beim Installieren von {package}")
                return False
    
    return True

def setup_paths():
    """Richtet die notwendigen Pfade ein."""
    print("📁 Richte Pfade ein...")
    
    # Aktuelles Verzeichnis
    current_dir = Path(__file__).parent
    print(f"📂 Aktuelles Verzeichnis: {current_dir}")
    
    # Core-Verzeichnis hinzufügen
    core_path = current_dir / 'core'
    if core_path.exists():
        sys.path.insert(0, str(core_path))
        print(f"✅ Core-Pfad hinzugefügt: {core_path}")
    else:
        print(f"❌ Core-Verzeichnis nicht gefunden: {core_path}")
        return False
    
    # API-Verzeichnis hinzufügen
    api_path = current_dir / 'api'
    if api_path.exists():
        sys.path.insert(0, str(api_path))
        print(f"✅ API-Pfad hinzugefügt: {api_path}")
    else:
        print(f"❌ API-Verzeichnis nicht gefunden: {api_path}")
        return False
    
    return True

def start_api():
    """Startet die Incident Response API."""
    print("🚀 Starte Incident Response API...")
    
    try:
        # Import der API
        from api.incident_response_api import create_incident_response_api
        
        # API erstellen und starten
        api = create_incident_response_api()
        print("✅ Incident Response API erfolgreich erstellt")
        
        # API starten
        api.run(host='0.0.0.0', port=5002, debug=True)
        
    except ImportError as e:
        print(f"❌ Import-Fehler: {e}")
        print("💡 Stelle sicher, dass alle Dateien vorhanden sind")
        return False
    except Exception as e:
        print(f"❌ Fehler beim Starten der API: {e}")
        return False
    
    return True

def main():
    """Hauptfunktion."""
    print("🛡️ NetzDefender AI - Incident Response API Starter")
    print("=" * 50)
    
    # Abhängigkeiten installieren
    if not install_dependencies():
        print("❌ Fehler beim Installieren der Abhängigkeiten")
        return
    
    # Pfade einrichten
    if not setup_paths():
        print("❌ Fehler beim Einrichten der Pfade")
        return
    
    # API starten
    if not start_api():
        print("❌ Fehler beim Starten der API")
        return
    
    print("✅ Incident Response API erfolgreich gestartet!")

if __name__ == '__main__':
    main()
