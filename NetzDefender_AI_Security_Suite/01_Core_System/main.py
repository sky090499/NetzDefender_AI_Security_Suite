# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import sys
import signal
import time
import threading
from datetime import datetime
from config.settings import CONFIG
from core.database import db
from core.network_monitor import network_monitor
from core.alert_system import alert_system
from api.security_api import api_server
from app_interface.app_api import companion_server
from utils.logger import log_event
from detection import init_detector, attack_detector
from notification.notifier import notifier
from training.training_service import create_training_service

class NetzDefenderAI:
    """Hauptklasse für das intelligente Netzwerk-Sicherheitssystem."""
    
    def __init__(self):
        self.running = False
        self.components = {
            'database': db,
            'network_monitor': network_monitor,
            'alert_system': alert_system,
            'api_server': api_server,
            'companion_app': companion_server
        }
        
        # Signal Handler für graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def start(self):
        """Startet das komplette Sicherheitssystem."""
        print("\n" + "="*60)
        print("[NETZDEFENDER AI] INTELLIGENTES SICHERHEITSSYSTEM")
        print("[CEDRIC LAUTERBACH] Entwickelt 2025")
        print("="*60)
        
        # Bestimme den aktuellen Modus
        current_mode = CONFIG.get('mode', 'test').lower()
        if current_mode not in ['test', 'live']:
            print(f"[WARNUNG] Ungültiger Modus '{current_mode}'. Verwende Standardmodus 'test'.")
            current_mode = 'test'
        
        print(f"\n[CONFIG] Systemkonfiguration:")
        print(f"   * Modus: {current_mode.upper()} ({(current_mode == 'test' and 'Testdaten' or 'Echte Netzwerküberwachung')})")
        print(f"   * Scan-Intervall: {CONFIG['scan_interval_seconds']}s")
        print(f"   * ML-Erkennung: {'Aktiviert' if CONFIG['ml_enabled'] else 'Deaktiviert'}")
        print(f"   * API-Server: {'Aktiviert' if CONFIG['api_enabled'] else 'Deaktiviert'}")
        
        # Setze die entsprechenden Einstellungen basierend auf dem Modus
        if current_mode == 'test':
            CONFIG['simulation_mode'] = True
            CONFIG['run_mode'] = 'test'
            print("   * HINWEIS: System läuft im Testmodus mit simulierten Daten")
        else:  # live mode
            CONFIG['simulation_mode'] = False
            CONFIG['run_mode'] = 'production'
            print("   * HINWEIS: System überwacht das echte Netzwerk")
        
        self.running = True
        
        try:
            # Starte alle Komponenten
            self._start_components()
            
            # Initialisiere den Training-Service
            self.training_service = create_training_service(
                detector=attack_detector,
                config={
                    'training_interval': 3600,  # 1 Stunde
                    'auto_update': True
                }
            )
            
            # Starte den Training-Service
            if current_mode in ['training', 'hybrid']:
                self.training_service.start()
                print("🔧 Training-Service gestartet (automatische Aktualisierung aktiviert)")
            
            # Startbenachrichtigung senden
            notifier.notify_status(
                "SYSTEMSTART",
                f"NetzDefender AI Security Suite gestartet (Modus: {current_mode.upper()})"
            )
            
            # Hauptüberwachungsschleife
            self._main_loop()
            
        except KeyboardInterrupt:
            print("\n[SHUTDOWN] Shutdown durch Benutzer initiiert...")
        except Exception as e:
            print(f"\n[ERROR] Kritischer Fehler: {e}")
            log_event(f"Kritischer Systemfehler: {e}")
        finally:
            self._shutdown()
    
    def _start_components(self):
        """Startet alle Systemkomponenten."""
        print("\n[START] Starte Systemkomponenten...")
        
        # Angriffsdetektor initialisieren
        init_detector(CONFIG)
        print("   [OK] Angriffsdetektor initialisiert")
        
        # Alert-System starten
        alert_system.start()
        print("   [OK] Alert-System gestartet")
        
        # Netzwerk-Monitoring starten
        if not CONFIG['simulation_mode']:
            network_monitor.start_monitoring()
            print("   [OK] Netzwerk-Monitoring gestartet")
        else:
            print("   [SIM] Netzwerk-Monitoring im Simulationsmodus")
        
        # API-Server starten
        if CONFIG['api_enabled']:
            api_server.start()
            print(f"   [OK] API-Server gestartet (Port {CONFIG['api_port']})")
        
                    # Threat Intelligence API starten
            try:
                from api.threat_intelligence_api import create_threat_intelligence_api
                self.threat_api = create_threat_intelligence_api(CONFIG)
                # Starte API in separatem Thread
                import threading
                threat_thread = threading.Thread(target=self.threat_api.run, daemon=True)
                threat_thread.start()
                print("   [OK] Threat Intelligence API gestartet (Port 5001)")
            except Exception as e:
                print(f"   [WARN] Threat Intelligence API konnte nicht gestartet werden: {e}")
                self.threat_api = None
            
            # Incident Response API starten
            try:
                from api.incident_response_api import create_incident_response_api
                self.incident_api = create_incident_response_api(CONFIG)
                # Starte API in separatem Thread
                import threading
                incident_thread = threading.Thread(target=self.incident_api.run, daemon=True)
                incident_thread.start()
                print("   [OK] Incident Response API gestartet (Port 5002)")
            except Exception as e:
                print(f"   [WARN] Incident Response API konnte nicht gestartet werden: {e}")
                self.incident_api = None
        
        # Willkommensnachricht
        alert_system.send_alert(
            alert_type="SYSTEM_START",
            title="NetzDefender AI gestartet",
            message=f"System erfolgreich im {CONFIG['run_mode']}-Modus gestartet.",
            severity="LOW"
        )
        
        print("\n[SUCCESS] Alle Komponenten erfolgreich gestartet!")
        print("[MONITOR] System ueberwacht jetzt das Netzwerk...\n")
    
    def _main_loop(self):
        """Hauptüberwachungsschleife."""
        last_stats_time = time.time()
        stats_interval = 300  # 5 Minuten
        
        while self.running:
            try:
                # Simulationsmodus: Generiere Test-Angriffe
                if CONFIG['simulation_mode']:
                    self._run_simulation_cycle()
                
                # Periodische Statistiken
                if time.time() - last_stats_time > stats_interval:
                    self._log_system_statistics()
                    last_stats_time = time.time()
                
                # Kurze Pause
                time.sleep(CONFIG['scan_interval_seconds'])
                
            except Exception as e:
                log_event(f"Fehler in Hauptschleife: {e}")
                time.sleep(5)
    
    def _run_simulation_cycle(self):
        """Führt einen Simulationszyklus durch."""
        import random
        
        # Gelegentlich simulierte Angriffe generieren (10% Chance)
        if random.random() < 0.1:
            # Simuliere eine zufällige IP
            ip = f"192.168.1.{random.randint(1, 254)}"
            
            # Erhöhe den Zähler für diese IP, um einen Angriff zu simulieren
            for _ in range(150):  # Mehr als das Limit für die Erkennung
                attack_detector.detect_attack(ip)
            
            # Simuliere einen Angriff über den Netzwerkmonitor
            event_id = network_monitor.simulate_attack_detection()
            if event_id:
                print(f"[SIM] Simulierter Angriff generiert (Event ID: {event_id})")
        
        # Teste zufällige IPs auf Blacklist
        if random.random() < 0.05:  # 5% Chance pro Zyklus
            ip = f"10.0.0.{random.randint(1, 254)}"
            is_blocked, reason = attack_detector.detect_attack(ip)
            if is_blocked:
                print(f"[DETECTION] Angriff erkannt von {ip}: {reason}")
    
    def _log_system_statistics(self):
        """Protokolliert Systemstatistiken."""
        try:
            stats = network_monitor.get_network_statistics()
            alert_stats = alert_system.get_alert_statistics()
            
            log_event(f"📊 Systemstatistiken - Verbindungen: {stats.get('total_connections', 0)}, "
                     f"Verdächtige IPs: {stats.get('suspicious_ips_count', 0)}, "
                     f"Alerts: {alert_stats.get('total_alerts', 0)}")
            
        except Exception as e:
            log_event(f"Fehler bei Statistik-Logging: {e}")
    
    def _signal_handler(self, signum, frame):
        """Behandelt Shutdown-Signale."""
        print(f"\n⚠️  Signal {signum} empfangen. Shutdown wird eingeleitet...")
        self.running = False
    
    def _shutdown(self):
        """Fährt das System geordnet herunter."""
        print("\n[SHUTDOWN] Fahre System herunter...")
        
        # Stoppe den Training-Service falls aktiv
        if hasattr(self, 'training_service'):
            print("  - Stoppe Training-Service...")
            self.training_service.stop()
        
        notifier.notify_status("SHUTDOWN", "NetzDefender AI Security Suite wird heruntergefahren")
        self.running = False      # Stoppe alle Komponenten
        try:
            network_monitor.stop_monitoring()
            print("   [OK] Netzwerk-Monitoring gestoppt")
        except:
            pass
        
        try:
            alert_system.stop()
            print("   [OK] Alert-System gestoppt")
        except:
            pass
        
        try:
            api_server.stop()
            print("   [OK] API-Server gestoppt")
        except:
            pass
        
        # Abschlussnachricht
        print("\n[SUCCESS] NetzDefender AI erfolgreich beendet.")
        print("[INFO] Logs und Daten wurden gespeichert.")
        print("[GOODBYE] Auf Wiedersehen!\n")
        
        log_event("System ordnungsgemäß heruntergefahren")

def run_tests():
    """Führt Systemtests durch."""
    print("\n[TEST] SYSTEMTESTS WERDEN DURCHGEFUEHRT...\n")
    
    # Test 1: Datenbank
    print("[1] Teste Datenbank...")
    try:
        test_event_id = db.log_security_event(
            event_type="TEST",
            source_ip="192.0.2.1",
            description="Systemtest"
        )
        print(f"   [OK] Datenbank funktioniert (Event ID: {test_event_id})")
    except Exception as e:
        print(f"   [ERROR] Datenbankfehler: {e}")
    
    # Test 2: Alert-System
    print("\n[2] Teste Alert-System...")
    try:
        alert_system.start()
        alert_system.test_alert_system()
        print("   [OK] Alert-System funktioniert")
        time.sleep(2)
        alert_system.stop()
    except Exception as e:
        print(f"   [ERROR] Alert-System Fehler: {e}")
    
    # Test 3: Netzwerk-Monitor (Simulation)
    print("\n[3] Teste Netzwerk-Monitor...")
    try:
        event_id = network_monitor.simulate_attack_detection()
        print(f"   [OK] Netzwerk-Monitor funktioniert (Event ID: {event_id})")
    except Exception as e:
        print(f"   [ERROR] Netzwerk-Monitor Fehler: {e}")
    
    print("\n[SUCCESS] Systemtests abgeschlossen!\n")

def show_help():
    """Zeigt Hilfe-Informationen."""
    print("\n🛡️  NETZDEFENDER AI - KOMMANDOZEILEN-OPTIONEN\n")
    print("Verwendung: python main.py [OPTION]\n")
    print("Optionen:")
    print("  (keine)     Startet das Sicherheitssystem")
    print("  --test      Führt Systemtests durch")
    print("  --help      Zeigt diese Hilfe an")
    print("  --version   Zeigt Versionsinformationen")
    print("  --config    Zeigt aktuelle Konfiguration")
    print("\nBeispiele:")
    print("  python main.py          # Normaler Start")
    print("  python main.py --test   # Nur Tests ausführen")
    print("\n🔒 Entwickelt von Cedric Lauterbach - 2025\n")

def show_version():
    """Zeigt Versionsinformationen."""
    print("\n🛡️  NetzDefender AI")
    print("📅 Version: 2025.1.0")
    print("👨‍💻 Entwickler: Cedric Lauterbach")
    print("🏢 Projekt: Netzwerk KI Sicherheitsprojekt")
    print("📅 Jahr: 2025")
    print("🔒 Alle Rechte vorbehalten\n")

def show_config():
    """Zeigt aktuelle Konfiguration."""
    print("\n⚙️  AKTUELLE SYSTEMKONFIGURATION\n")
    
    important_configs = [
        ('mode', 'Modus (test/live)'),
        ('run_mode', 'Betriebsmodus (veraltet)'),
        ('simulation_mode', 'Simulationsmodus (veraltet)'),
        ('scan_interval_seconds', 'Scan-Intervall (s)'),
        ('blacklist_enabled', 'Blacklist aktiviert'),
        ('ml_enabled', 'ML-Erkennung aktiviert'),
        ('api_enabled', 'API-Server aktiviert'),
        ('api_port', 'API-Port'),
        ('email_alerts_enabled', 'E-Mail-Alerts'),
        ('webhook_alerts_enabled', 'Webhook-Alerts')
    ]
    
    for key, description in important_configs:
        value = CONFIG.get(key, 'Nicht konfiguriert')
        print(f"  {description:<25}: {value}")
    
    print("\n[INFO] Vollstaendige Konfiguration in config/settings.py\n")

def main():
    """Haupteinstiegspunkt der Anwendung."""
    
    # Kommandozeilen-Argumente verarbeiten
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['--help', '-h']:
            show_help()
            return
        elif arg in ['--version', '-v']:
            show_version()
            return
        elif arg in ['--test', '-t']:
            run_tests()
            return
        elif arg in ['--config', '-c']:
            show_config()
            return
        else:
            print(f"[ERROR] Unbekannte Option: {arg}")
            print("[INFO] Verwende --help fuer Hilfe")
            return
    
    # Starte das Hauptsystem
    system = NetzDefenderAI()
    system.start()

if __name__ == "__main__":
    main()

