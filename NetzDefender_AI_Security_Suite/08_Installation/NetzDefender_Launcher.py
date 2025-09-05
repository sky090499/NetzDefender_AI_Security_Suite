# 🛡️ NetzDefender AI - Universal Launcher
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🚀 Universeller Starter für alle Editionen und Modi

import os
import sys
import json
import subprocess
from pathlib import Path

# Multi-Server AI Manager importieren
sys.path.append(os.path.join(os.path.dirname(__file__), 'Multi_Server_AI'))
from server_manager import MultiServerAIManager

class NetzDefenderLauncher:
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.editions = {
            "HOME": "NetzDefender_HOME",
            "BUSINESS": "NetzDefender_BUSINESS", 
            "ENTERPRISE": "NetzDefender_ENTERPRISE"
        }
        self.selected_edition = None
        self.selected_mode = None
        
    def show_main_menu(self):
        """Zeigt Haupt-Startmenü."""
        print("\n" + "="*80)
        print("🛡️  NETZDEFENDER AI - UNIVERSAL LAUNCHER")
        print("🔒  Entwickelt von Cedric Lauterbach - 2025")
        print("💰  Kommerzielle Sicherheitslösung für alle Unternehmensgrößen")
        print("="*80)
        print()
        print("Schritt 1: Wählen Sie Ihre Edition:")
        print()
        print("🏠 [1] HOME Edition      - 29€/Jahr (Privatpersonen, bis 10 Geräte)")
        print("🏢 [2] BUSINESS Edition  - 199€/Monat (KMU, bis 1.000 Geräte)")
        print("🏭 [3] ENTERPRISE Edition - 1.299€/Monat (Konzerne, unbegrenzt)")
        print()
        print("ℹ️  [4] Edition-Vergleich anzeigen")
        print("🚪 [0] Beenden")
        print()
        
        while True:
            try:
                choice = input("Ihre Wahl (0-4): ").strip()
                
                if choice == "1":
                    return self.select_edition("HOME")
                elif choice == "2":
                    return self.select_edition("BUSINESS")
                elif choice == "3":
                    return self.select_edition("ENTERPRISE")
                elif choice == "4":
                    self.show_edition_comparison()
                elif choice == "0":
                    print("Auf Wiedersehen!")
                    return False
                else:
                    print("❌ Ungültige Auswahl! Bitte wählen Sie 0-4.")
                    
            except KeyboardInterrupt:
                print("\n\nProgramm beendet.")
                return False
    
    def show_edition_comparison(self):
        """Zeigt detaillierten Edition-Vergleich."""
        print("\n" + "="*80)
        print("📊 EDITION-VERGLEICH")
        print("="*80)
        
        comparison = {
            "Feature": ["Preis", "Geräte", "Benutzer", "KI-Erkennung", "API-Zugriff", 
                       "VPN-Server", "Backup-System", "Support", "Multi-Server"],
            "HOME": ["29€/Jahr", "10", "1", "Basic", "❌", "❌", "❌", "Community", "❌"],
            "BUSINESS": ["199€/Monat", "1.000", "10", "Advanced", "✅", "❌", "❌", "E-Mail", "✅"],
            "ENTERPRISE": ["1.299€/Monat", "Unbegrenzt", "Unbegrenzt", "Premium", "✅", "✅", "✅", "24/7", "✅"]
        }
        
        # Tabelle formatieren
        print(f"{'Feature':<15} {'HOME':<15} {'BUSINESS':<15} {'ENTERPRISE':<15}")
        print("-" * 65)
        
        for i, feature in enumerate(comparison["Feature"]):
            print(f"{feature:<15} {comparison['HOME'][i]:<15} {comparison['BUSINESS'][i]:<15} {comparison['ENTERPRISE'][i]:<15}")
        
        print("\n" + "="*80)
        print("💡 EMPFEHLUNGEN:")
        print("🏠 HOME: Perfekt für Privatpersonen und Home-Office")
        print("🏢 BUSINESS: Ideal für kleine und mittlere Unternehmen")
        print("🏭 ENTERPRISE: Vollausstattung für Konzerne und kritische Infrastruktur")
        print("="*80)
        input("Drücken Sie Enter um fortzufahren...")
    
    def select_edition(self, edition):
        """Wählt Edition und startet Modus-Auswahl."""
        self.selected_edition = edition
        edition_path = os.path.join(self.base_path, self.editions[edition])
        
        if not os.path.exists(edition_path):
            print(f"❌ {edition} Edition nicht gefunden in: {edition_path}")
            print("💡 Bitte installieren Sie die gewünschte Edition zuerst.")
            input("Drücken Sie Enter um fortzufahren...")
            return True
        
        print(f"\n✅ {edition} Edition ausgewählt")
        
        # Lade Edition-spezifische Konfiguration
        config_path = os.path.join(edition_path, "config", "settings.py")
        if os.path.exists(config_path):
            print(f"📋 Lade {edition} Konfiguration...")
        
        # Zeige verfügbare Modi basierend auf Edition
        return self.show_mode_selection(edition)
    
    def show_mode_selection(self, edition):
        """Zeigt Modus-Auswahl basierend auf Edition."""
        print(f"\n" + "="*80)
        print(f"🎯 {edition} EDITION - MODUS AUSWAHL")
        print("="*80)
        print()
        print("Schritt 2: Wählen Sie den Betriebsmodus:")
        print()
        
        # Basis-Modi für alle Editionen
        modes = [
            ("🔴 [1] LIVE-MODUS", "Produktiver Schutz mit Echtzeitüberwachung"),
            ("⚪ [2] OFFLINE-MODUS", "Lokaler Schutz ohne Server-Verbindung"),
            ("❓ [3] HILFE", "Detaillierte Modus-Erklärungen")
        ]
        
        # Erweiterte Modi für BUSINESS und ENTERPRISE
        if edition in ["BUSINESS", "ENTERPRISE"]:
            modes.insert(1, ("🟡 [4] TRAINING-MODUS", "KI lernt kontinuierlich neue Angriffe"))
            modes.insert(2, ("🔵 [5] TEST-MODUS", "Sicheres Testen neuer KI-Modelle"))
            modes.insert(3, ("🟢 [6] HYBRID-MODUS", "Live + Training gleichzeitig"))
        
        # Multi-Server nur für ENTERPRISE
        if edition == "ENTERPRISE":
            modes.insert(-1, ("🌐 [7] MULTI-SERVER", "Vollständiges Server-Management"))
        
        modes.append(("🔙 [8] ZURÜCK", "Zurück zur Edition-Auswahl"))
        modes.append(("🚪 [0] BEENDEN", "Programm beenden"))
        
        for mode_info in modes:
            mode, description = mode_info
            print(f"{mode:<20} - {description}")
        
        print()
        
        while True:
            try:
                choice = input("Ihre Wahl: ").strip()
                
                if choice == "1":
                    return self.start_mode("live", edition)
                elif choice == "2":
                    return self.start_mode("offline", edition)
                elif choice == "3":
                    self.show_mode_help(edition)
                elif choice == "4" and edition in ["BUSINESS", "ENTERPRISE"]:
                    return self.start_mode("training", edition)
                elif choice == "5" and edition in ["BUSINESS", "ENTERPRISE"]:
                    return self.start_mode("test", edition)
                elif choice == "6" and edition in ["BUSINESS", "ENTERPRISE"]:
                    return self.start_mode("hybrid", edition)
                elif choice == "7" and edition == "ENTERPRISE":
                    return self.start_multi_server_mode(edition)
                elif choice == "8":
                    return True  # Zurück zum Hauptmenü
                elif choice == "0":
                    return False  # Beenden
                else:
                    print("❌ Ungültige Auswahl!")
                    
            except KeyboardInterrupt:
                return False
    
    def show_mode_help(self, edition):
        """Zeigt Hilfe für verfügbare Modi."""
        print(f"\n" + "="*80)
        print(f"❓ {edition} EDITION - MODUS-HILFE")
        print("="*80)
        
        help_text = {
            "🔴 LIVE-MODUS": [
                "• Produktiver Echtzeitschutz für Ihr Netzwerk",
                "• Automatische Angriffserkennung und -blockierung", 
                "• Sofortige Benachrichtigungen bei Bedrohungen",
                "• Optimiert für maximale Performance"
            ],
            "⚪ OFFLINE-MODUS": [
                "• Funktioniert ohne Internet-Verbindung",
                "• Lokale KI mit vortrainierten Modellen",
                "• Ideal für isolierte oder sichere Netzwerke",
                "• Basis-Schutz mit reduzierten Features"
            ]
        }
        
        if edition in ["BUSINESS", "ENTERPRISE"]:
            help_text.update({
                "🟡 TRAINING-MODUS": [
                    "• KI lernt kontinuierlich neue Angriffsmuster",
                    "• Automatische Modell-Updates",
                    "• Verbessert Erkennungsgenauigkeit über Zeit",
                    "• Sammelt und analysiert Bedrohungsdaten"
                ],
                "🔵 TEST-MODUS": [
                    "• Sicheres Testen neuer KI-Modelle",
                    "• Sandbox-Umgebung ohne Produktionsrisiko",
                    "• Performance-Messungen und Validierung",
                    "• Keine Auswirkung auf Live-System"
                ],
                "🟢 HYBRID-MODUS": [
                    "• Kombiniert Live-Schutz mit Lernen",
                    "• Beste Performance und kontinuierliche Verbesserung",
                    "• Automatische KI-Synchronisation",
                    "• Empfohlen für optimale Sicherheit"
                ]
            })
        
        if edition == "ENTERPRISE":
            help_text["🌐 MULTI-SERVER"] = [
                "• Vollständiges Server-Management",
                "• Live-, Training- und Test-Server",
                "• Erweiterte KI-Orchestrierung",
                "• Maximum an Flexibilität und Kontrolle"
            ]
        
        for mode, features in help_text.items():
            print(f"\n{mode}:")
            for feature in features:
                print(f"  {feature}")
        
        print("\n" + "="*80)
        input("Drücken Sie Enter um fortzufahren...")
    
    def start_mode(self, mode, edition):
        """Startet das System im gewählten Modus."""
        print(f"\n🚀 Starte {edition} Edition im {mode.upper()}-Modus...")
        
        # Pfad zur gewählten Edition
        edition_path = os.path.join(self.base_path, self.editions[edition])
        main_script = os.path.join(edition_path, "main.py")
        
        if not os.path.exists(main_script):
            print(f"❌ main.py nicht gefunden in {edition_path}")
            return True
        
        try:
            # Starte das System mit gewählten Parametern
            cmd = [
                sys.executable, 
                main_script,
                f"--edition={edition.lower()}",
                f"--mode={mode}",
                "--launcher=true"
            ]
            
            print(f"📋 Kommando: {' '.join(cmd)}")
            print("🔄 System wird gestartet...")
            print("="*80)
            
            # Starte das System
            process = subprocess.Popen(cmd, cwd=edition_path)
            process.wait()
            
            return False  # Beende Launcher nach System-Start
            
        except Exception as e:
            print(f"❌ Fehler beim Starten: {e}")
            input("Drücken Sie Enter um fortzufahren...")
            return True
    
    def start_multi_server_mode(self, edition):
        """Startet erweiterten Multi-Server Modus für Enterprise."""
        print(f"\n🌐 Starte {edition} Multi-Server Management...")
        
        # Konfiguration für Multi-Server
        config = {
            "live_server_host": "live.netzdefender-ai.com",
            "training_server_host": "training.netzdefender-ai.com",
            "test_server_host": "test.netzdefender-ai.com",
            "ai_sync_enabled": True,
            "auto_learning": True
        }
        
        # Multi-Server Manager starten
        manager = MultiServerAIManager(config)
        selected_mode = manager.show_startup_menu()
        
        if selected_mode:
            # Starte das System mit Multi-Server Konfiguration
            return self.start_with_server_config(edition, selected_mode)
        
        return True  # Zurück zum Menü
    
    def start_with_server_config(self, edition, server_config):
        """Startet System mit Multi-Server Konfiguration."""
        print(f"\n🚀 Starte {edition} mit Multi-Server Konfiguration...")
        
        # Speichere Server-Konfiguration
        config_file = os.path.join(self.base_path, self.editions[edition], "server_config.json")
        with open(config_file, 'w') as f:
            json.dump(server_config, f, indent=2)
        
        # Starte das System
        return self.start_mode(server_config['mode'], edition)
    
    def run(self):
        """Hauptschleife des Launchers."""
        while True:
            if not self.show_main_menu():
                break
        
        print("\n👋 Vielen Dank für die Nutzung von NetzDefender AI!")
        print("🔒 Ihr Netzwerk bleibt sicher!")

if __name__ == "__main__":
    launcher = NetzDefenderLauncher()
    launcher.run()
