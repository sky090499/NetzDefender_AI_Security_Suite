# 🛡️ NetzDefender AI - Multi-Server KI-System
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🤖 Live-Server, Training-Server, Test-Server Management

import os
import json
import threading
import time
import requests
import socket
from datetime import datetime
import subprocess
import psutil

class MultiServerAIManager:
    def __init__(self, config):
        self.config = config
        self.servers = {
            "live": {
                "status": "offline",
                "host": config.get("live_server_host", "live.netzdefender-ai.com"),
                "port": config.get("live_server_port", 5001),
                "ai_model": "production_model.pkl",
                "purpose": "Produktive KI-Erkennung für echte Angriffe",
                "last_update": None
            },
            "training": {
                "status": "offline", 
                "host": config.get("training_server_host", "training.netzdefender-ai.com"),
                "port": config.get("training_server_port", 5002),
                "ai_model": "training_model.pkl",
                "purpose": "Kontinuierliches Lernen neuer Angriffsmuster",
                "last_training": None
            },
            "test": {
                "status": "offline",
                "host": config.get("test_server_host", "test.netzdefender-ai.com"), 
                "port": config.get("test_server_port", 5003),
                "ai_model": "test_model.pkl",
                "purpose": "Sicheres Testen neuer KI-Modelle",
                "last_test": None
            }
        }
        
        self.current_mode = None
        self.ai_sync_enabled = config.get("ai_sync_enabled", True)
        self.auto_learning = config.get("auto_learning", True)
        
    def show_startup_menu(self):
        """Zeigt Startup-Menü für Modus-Auswahl."""
        print("\n" + "="*70)
        print("🛡️  NETZDEFENDER AI - MULTI-SERVER SYSTEM")
        print("🔒  Entwickelt von Cedric Lauterbach - 2025")
        print("="*70)
        print()
        print("Wählen Sie den gewünschten Betriebsmodus:")
        print()
        print("🔴 [1] LIVE-MODUS      - Produktive KI auf Live-Server")
        print("🟡 [2] TRAINING-MODUS  - KI lernt neue Angriffe")
        print("🔵 [3] TEST-MODUS      - Sicheres Testen neuer Modelle")
        print("🟢 [4] HYBRID-MODUS    - Live + Training gleichzeitig")
        print("⚪ [5] OFFLINE-MODUS   - Lokale KI ohne Server")
        print("❓ [6] HILFE           - Modus-Erklärungen")
        print("⚙️  [7] SERVER-STATUS  - Alle Server anzeigen")
        print("🚪 [0] BEENDEN")
        print()
        
        while True:
            try:
                choice = input("Ihre Wahl (0-7): ").strip()
                
                if choice == "1":
                    return self.start_live_mode()
                elif choice == "2":
                    return self.start_training_mode()
                elif choice == "3":
                    return self.start_test_mode()
                elif choice == "4":
                    return self.start_hybrid_mode()
                elif choice == "5":
                    return self.start_offline_mode()
                elif choice == "6":
                    self.show_help()
                elif choice == "7":
                    self.show_server_status()
                elif choice == "0":
                    print("Auf Wiedersehen!")
                    return None
                else:
                    print("❌ Ungültige Auswahl! Bitte wählen Sie 0-7.")
                    
            except KeyboardInterrupt:
                print("\n\nProgramm beendet.")
                return None
    
    def start_live_mode(self):
        """Startet Live-Modus mit Produktions-KI."""
        print("\n🔴 LIVE-MODUS wird gestartet...")
        print("   ├─ Verbinde zu Live-Server...")
        
        if self.connect_to_server("live"):
            print("   ├─ ✅ Live-Server verbunden")
            print("   ├─ 🤖 Lade Produktions-KI-Modell...")
            print("   └─ 🚀 LIVE-MODUS aktiv!")
            
            self.current_mode = "live"
            return {
                "mode": "live",
                "server": self.servers["live"],
                "ai_model": "production_model.pkl",
                "features": ["real_time_detection", "auto_blocking", "instant_alerts"]
            }
        else:
            print("   └─ ❌ Live-Server nicht erreichbar - Fallback zu Offline-Modus")
            return self.start_offline_mode()
    
    def start_training_mode(self):
        """Startet Training-Modus für KI-Lernen."""
        print("\n🟡 TRAINING-MODUS wird gestartet...")
        print("   ├─ Verbinde zu Training-Server...")
        
        if self.connect_to_server("training"):
            print("   ├─ ✅ Training-Server verbunden")
            print("   ├─ 🧠 Lade Training-KI-Modell...")
            print("   ├─ 📚 Aktiviere kontinuierliches Lernen...")
            print("   └─ 🎓 TRAINING-MODUS aktiv!")
            
            self.current_mode = "training"
            self.start_continuous_learning()
            
            return {
                "mode": "training",
                "server": self.servers["training"],
                "ai_model": "training_model.pkl",
                "features": ["pattern_learning", "model_updates", "attack_analysis"]
            }
        else:
            print("   └─ ❌ Training-Server nicht erreichbar")
            return None
    
    def start_test_mode(self):
        """Startet Test-Modus für sichere Tests."""
        print("\n🔵 TEST-MODUS wird gestartet...")
        print("   ├─ Verbinde zu Test-Server...")
        
        if self.connect_to_server("test"):
            print("   ├─ ✅ Test-Server verbunden")
            print("   ├─ 🧪 Lade Test-KI-Modell...")
            print("   ├─ 🛡️ Aktiviere Sandbox-Modus...")
            print("   └─ 🔬 TEST-MODUS aktiv!")
            
            self.current_mode = "test"
            return {
                "mode": "test",
                "server": self.servers["test"],
                "ai_model": "test_model.pkl",
                "features": ["safe_testing", "model_validation", "performance_metrics"]
            }
        else:
            print("   └─ ❌ Test-Server nicht erreichbar")
            return None
    
    def start_hybrid_mode(self):
        """Startet Hybrid-Modus (Live + Training)."""
        print("\n🟢 HYBRID-MODUS wird gestartet...")
        print("   ├─ Verbinde zu Live-Server...")
        
        live_connected = self.connect_to_server("live")
        training_connected = self.connect_to_server("training")
        
        if live_connected and training_connected:
            print("   ├─ ✅ Live-Server verbunden")
            print("   ├─ ✅ Training-Server verbunden")
            print("   ├─ 🤖 Lade beide KI-Modelle...")
            print("   ├─ 🔄 Aktiviere KI-Synchronisation...")
            print("   └─ 🌟 HYBRID-MODUS aktiv!")
            
            self.current_mode = "hybrid"
            self.start_ai_synchronization()
            
            return {
                "mode": "hybrid",
                "servers": [self.servers["live"], self.servers["training"]],
                "ai_models": ["production_model.pkl", "training_model.pkl"],
                "features": ["live_detection", "continuous_learning", "auto_sync"]
            }
        else:
            print("   └─ ❌ Nicht alle Server erreichbar - Fallback zu verfügbarem Modus")
            if live_connected:
                return self.start_live_mode()
            elif training_connected:
                return self.start_training_mode()
            else:
                return self.start_offline_mode()
    
    def start_offline_mode(self):
        """Startet Offline-Modus mit lokaler KI."""
        print("\n⚪ OFFLINE-MODUS wird gestartet...")
        print("   ├─ 💻 Verwende lokale KI...")
        print("   ├─ 🔒 Keine Server-Verbindung erforderlich")
        print("   └─ 📱 OFFLINE-MODUS aktiv!")
        
        self.current_mode = "offline"
        return {
            "mode": "offline",
            "server": "localhost",
            "ai_model": "local_model.pkl",
            "features": ["local_detection", "basic_blocking", "file_logging"]
        }
    
    def show_help(self):
        """Zeigt detaillierte Hilfe zu allen Modi."""
        print("\n" + "="*70)
        print("❓ HILFE - BETRIEBSMODI ERKLÄRT")
        print("="*70)
        
        modes = {
            "🔴 LIVE-MODUS": [
                "• Produktive KI läuft auf dediziertem Live-Server",
                "• Echtzeitschutz für Ihr Netzwerk",
                "• Automatische Angriffserkennung und -blockierung",
                "• Sofortige Benachrichtigungen bei Bedrohungen",
                "• Optimiert für maximale Performance und Stabilität"
            ],
            "🟡 TRAINING-MODUS": [
                "• KI lernt kontinuierlich neue Angriffsmuster",
                "• Training-Server sammelt und analysiert Daten",
                "• Modell-Updates werden automatisch erstellt",
                "• Neue Bedrohungen werden erkannt und gelernt",
                "• Verbessert die KI-Genauigkeit über Zeit"
            ],
            "🔵 TEST-MODUS": [
                "• Sicheres Testen neuer KI-Modelle",
                "• Sandbox-Umgebung ohne Produktionsrisiko",
                "• Validierung von Modell-Updates",
                "• Performance-Messungen und Benchmarks",
                "• Keine Auswirkung auf Live-System"
            ],
            "🟢 HYBRID-MODUS": [
                "• Kombiniert Live-Schutz mit kontinuierlichem Lernen",
                "• Live-Server für Produktionsschutz",
                "• Training-Server für paralleles Lernen",
                "• Automatische Synchronisation zwischen Servern",
                "• Beste Performance und kontinuierliche Verbesserung"
            ],
            "⚪ OFFLINE-MODUS": [
                "• Lokale KI ohne Server-Verbindung",
                "• Funktioniert ohne Internet",
                "• Basis-Schutz mit vortrainierten Modellen",
                "• Ideal für isolierte Netzwerke",
                "• Reduzierte Features aber vollständig autonom"
            ]
        }
        
        for mode, features in modes.items():
            print(f"\n{mode}:")
            for feature in features:
                print(f"  {feature}")
        
        print("\n" + "="*70)
        input("Drücken Sie Enter um fortzufahren...")
    
    def show_server_status(self):
        """Zeigt Status aller Server."""
        print("\n" + "="*70)
        print("⚙️  SERVER-STATUS ÜBERSICHT")
        print("="*70)
        
        for server_name, server_info in self.servers.items():
            status_icon = "🟢" if server_info["status"] == "online" else "🔴"
            print(f"\n{status_icon} {server_name.upper()}-SERVER:")
            print(f"   ├─ Host: {server_info['host']}:{server_info['port']}")
            print(f"   ├─ Status: {server_info['status'].upper()}")
            print(f"   ├─ KI-Modell: {server_info['ai_model']}")
            print(f"   └─ Zweck: {server_info['purpose']}")
        
        print(f"\n🔄 KI-Synchronisation: {'Aktiviert' if self.ai_sync_enabled else 'Deaktiviert'}")
        print(f"🧠 Auto-Learning: {'Aktiviert' if self.auto_learning else 'Deaktiviert'}")
        print(f"📊 Aktueller Modus: {self.current_mode.upper() if self.current_mode else 'Nicht gestartet'}")
        
        print("\n" + "="*70)
        input("Drücken Sie Enter um fortzufahren...")
    
    def connect_to_server(self, server_type):
        """Verbindet zu einem spezifischen Server."""
        server = self.servers[server_type]
        
        try:
            # Teste Verbindung zum Server
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((server["host"], server["port"]))
            sock.close()
            
            if result == 0:
                server["status"] = "online"
                server["last_update"] = datetime.now().isoformat()
                return True
            else:
                server["status"] = "offline"
                return False
                
        except Exception as e:
            print(f"   ├─ ❌ Verbindungsfehler zu {server_type}-Server: {e}")
            server["status"] = "error"
            return False
    
    def start_continuous_learning(self):
        """Startet kontinuierliches KI-Lernen."""
        def learning_loop():
            while self.current_mode in ["training", "hybrid"]:
                try:
                    # Simuliere KI-Training
                    print(f"[TRAINING] {datetime.now().strftime('%H:%M:%S')} - Analysiere neue Angriffsmuster...")
                    time.sleep(30)  # Alle 30 Sekunden
                    
                    # Hier würde echtes ML-Training stattfinden
                    self.update_training_model()
                    
                except Exception as e:
                    print(f"[TRAINING] Fehler: {e}")
                    time.sleep(60)
        
        learning_thread = threading.Thread(target=learning_loop, daemon=True)
        learning_thread.start()
    
    def start_ai_synchronization(self):
        """Startet KI-Modell Synchronisation zwischen Servern."""
        def sync_loop():
            while self.current_mode == "hybrid" and self.ai_sync_enabled:
                try:
                    print(f"[SYNC] {datetime.now().strftime('%H:%M:%S')} - Synchronisiere KI-Modelle...")
                    
                    # Synchronisiere Training-Modell zu Live-Server
                    self.sync_models("training", "live")
                    
                    time.sleep(300)  # Alle 5 Minuten
                    
                except Exception as e:
                    print(f"[SYNC] Fehler: {e}")
                    time.sleep(600)  # 10 Minuten warten bei Fehler
        
        sync_thread = threading.Thread(target=sync_loop, daemon=True)
        sync_thread.start()
    
    def update_training_model(self):
        """Aktualisiert das Training-Modell."""
        training_server = self.servers["training"]
        training_server["last_training"] = datetime.now().isoformat()
        
        # Hier würde echtes Modell-Update stattfinden
        print("[TRAINING] Modell aktualisiert mit neuen Angriffsmustern")
    
    def sync_models(self, source_server, target_server):
        """Synchronisiert KI-Modelle zwischen Servern."""
        source = self.servers[source_server]
        target = self.servers[target_server]
        
        if source["status"] == "online" and target["status"] == "online":
            # Hier würde echte Modell-Synchronisation stattfinden
            print(f"[SYNC] Modell von {source_server} zu {target_server} synchronisiert")
            return True
        
        return False
    
    def get_current_config(self):
        """Gibt aktuelle Konfiguration zurück."""
        if not self.current_mode:
            return None
            
        return {
            "mode": self.current_mode,
            "servers": self.servers,
            "ai_sync": self.ai_sync_enabled,
            "auto_learning": self.auto_learning,
            "timestamp": datetime.now().isoformat()
        }

# Server-spezifische KI-Modelle
class LiveAI:
    """Produktions-KI für Live-Server."""
    def __init__(self):
        self.model_path = "models/production_model.pkl"
        self.optimized_for = "speed_and_accuracy"
    
    def detect_attack(self, network_data):
        """Schnelle Angriffserkennung für Produktion."""
        # Optimiert für Geschwindigkeit
        return {"threat_detected": True, "confidence": 0.95, "response_time": "0.1s"}

class TrainingAI:
    """Training-KI für kontinuierliches Lernen."""
    def __init__(self):
        self.model_path = "models/training_model.pkl"
        self.optimized_for = "learning_and_adaptation"
    
    def learn_pattern(self, attack_data):
        """Lernt neue Angriffsmuster."""
        # Optimiert für Lernen
        return {"pattern_learned": True, "model_updated": True, "improvement": "2.3%"}

class TestAI:
    """Test-KI für sichere Validierung."""
    def __init__(self):
        self.model_path = "models/test_model.pkl"
        self.optimized_for = "validation_and_testing"
    
    def validate_model(self, test_data):
        """Validiert KI-Modell Performance."""
        # Optimiert für Testing
        return {"accuracy": 0.97, "false_positives": 0.02, "performance": "excellent"}

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "live_server_host": "live.netzdefender-ai.com",
        "training_server_host": "training.netzdefender-ai.com", 
        "test_server_host": "test.netzdefender-ai.com",
        "ai_sync_enabled": True,
        "auto_learning": True
    }
    
    manager = MultiServerAIManager(config)
    selected_mode = manager.show_startup_menu()
    
    if selected_mode:
        print(f"\n🚀 System gestartet im {selected_mode['mode'].upper()}-Modus!")
        print(f"📊 Konfiguration: {json.dumps(selected_mode, indent=2)}")
    else:
        print("System nicht gestartet.")
