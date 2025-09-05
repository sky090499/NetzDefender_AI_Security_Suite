#!/usr/bin/env python3
# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Einfacher Threat Intelligence API Starter
Löst alle Pfad- und Import-Probleme
"""

import os
import sys
from pathlib import Path

def setup_environment():
    """Richtet die Umgebung für die API ein."""
    print("🔧 Richte Umgebung ein...")
    
    # Aktuelles Verzeichnis
    current_dir = Path(__file__).parent.absolute()
    print(f"📍 Aktuelles Verzeichnis: {current_dir}")
    
    # Füge alle notwendigen Pfade hinzu
    paths_to_add = [
        str(current_dir),                    # Aktuelles Verzeichnis
        str(current_dir / 'core'),          # Core-Module
        str(current_dir / 'config'),        # Konfiguration
        str(current_dir / 'api'),           # API-Module
        str(current_dir / 'detection'),     # Detection-Module
    ]
    
    for path in paths_to_add:
        if path not in sys.path:
            sys.path.insert(0, path)
            print(f"   ✅ Pfad hinzugefügt: {path}")
    
    # Setze Arbeitsverzeichnis
    os.chdir(current_dir)
    print(f"   ✅ Arbeitsverzeichnis gesetzt: {os.getcwd()}")
    
    return True

def check_dependencies():
    """Prüft alle notwendigen Abhängigkeiten."""
    print("\n🔍 Prüfe Abhängigkeiten...")
    
    required_modules = [
        'flask',
        'flask_cors',
        'requests',
        'sqlite3',
        'pathlib'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module} fehlt")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n⚠️  Fehlende Module: {', '.join(missing_modules)}")
        print("💡 Installiere sie mit: pip install " + " ".join(missing_modules))
        return False
    
    print("   ✅ Alle Abhängigkeiten verfügbar")
    return True

def start_api():
    """Startet die Threat Intelligence API."""
    print("\n🚀 Starte Threat Intelligence API...")
    
    try:
        # Importiere die API
        from threat_intelligence_api import ThreatIntelligenceAPI
        
        # Erstelle Konfiguration
        config = {
            'threat_feeds': {
                'abuseipdb': {'enabled': False, 'api_key': ''},
                'virustotal': {'enabled': False, 'api_key': ''},
                'alienvault': {'enabled': False, 'api_key': ''}
            }
        }
        
        # Erstelle und starte API
        api = ThreatIntelligenceAPI(config)
        
        print("✅ API erfolgreich erstellt!")
        print("🌐 Starte auf Port 5001...")
        print("📍 Health Check: http://localhost:5001/health")
        print("🔍 MITRE Techniken: http://localhost:5001/api/mitre/techniques")
        print("📊 Statistiken: http://localhost:5001/api/statistics/attacks")
        print("\n💡 Drücke STRG+C zum Beenden")
        print("-" * 60)
        
        # Starte API
        api.run(host='0.0.0.0', port=5001, debug=False)
        
    except ImportError as e:
        print(f"❌ Import-Fehler: {e}")
        print("\n🔧 Lösungsvorschläge:")
        print("   1. Prüfe, ob alle Dateien vorhanden sind")
        print("   2. Starte das Script aus dem richtigen Verzeichnis")
        print("   3. Installiere fehlende Abhängigkeiten")
        return False
        
    except Exception as e:
        print(f"❌ Fehler beim API-Start: {e}")
        return False
    
    return True

def main():
    """Hauptfunktion."""
    print("🛡️ NetzDefender AI - Threat Intelligence API Starter")
    print("=" * 60)
    
    # Richte Umgebung ein
    if not setup_environment():
        print("❌ Umgebung konnte nicht eingerichtet werden")
        return
    
    # Prüfe Abhängigkeiten
    if not check_dependencies():
        print("❌ Abhängigkeiten fehlen")
        return
    
    # Starte API
    if not start_api():
        print("❌ API konnte nicht gestartet werden")
        return

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  API durch Benutzer beendet")
    except Exception as e:
        print(f"\n❌ Unerwarteter Fehler: {e}")
    
    print("\n🏁 Beendet")
