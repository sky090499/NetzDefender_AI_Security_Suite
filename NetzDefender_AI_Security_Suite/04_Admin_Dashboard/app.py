#!/usr/bin/env python3
# 🛡️ NetzDefender AI - Admin Dashboard
# 🚀 Hauptanwendung zum Starten des Admin-Dashboards

import os
import sys
import logging
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, str(Path(__file__).parent.absolute()))

# Importiere die Konfiguration
from config import (
    ServerConfig, DatabaseConfig, 
    LoggingConfig, MonitoringConfig
)

# Importiere das AdminDashboard
from admin_dashboard_api import AdminDashboardAPI

def main():
    """Hauptfunktion zum Starten des Admin-Dashboards"""
    try:
        # Admin-Dashboard initialisieren
        dashboard = AdminDashboardAPI()
        
        # Starte den Flask-Server
        print("=" * 70)
        print(f"NetzDefender AI Admin Dashboard")
        print("=" * 70)
        print(f"URL:      http://{ServerConfig.HOST}:{ServerConfig.PORT}")
        print(f"Debug:    {'Aktiviert' if ServerConfig.DEBUG else 'Deaktiviert'}")
        print("-" * 70)
        print(f"Datenbank: {DatabaseConfig.PATH}")
        print(f"Log-Level: {LoggingConfig.LOG_LEVEL}")
        print(f"Überwachung: Alle {MonitoringConfig.CHECK_INTERVAL} Sekunden")
        print("=" * 70)
        print("Drücken Sie STRG+C zum Beenden\n")
        
        dashboard.app.run(
            host=ServerConfig.HOST,
            port=ServerConfig.PORT,
            debug=ServerConfig.DEBUG,
            use_reloader=False
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Admin Dashboard wird beendet...")
    except Exception as e:
        logging.error(f"❌ Fehler beim Starten des Admin-Dashboards: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
