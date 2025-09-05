# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import psutil
import socket
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Set, Tuple
import ipaddress
from config.settings import CONFIG
from core.database import db
from utils.logger import log_event
from notification.notifier import notifier

class NetworkMonitor:
    """Erweiterte Netzwerk-Überwachung für Angriffserkennung."""
    
    def __init__(self):
        # Tracking-Datenstrukturen
        self.connection_tracker = defaultdict(list)  # IP -> [timestamps]
        self.port_scan_tracker = defaultdict(set)    # IP -> {ports}
        self.failed_connections = defaultdict(int)   # IP -> count
        self.suspicious_ips = set()                  # Gesperrte IPs
        self.monitoring = False
        self.monitor_thread = None
        self.cleanup_thread = None
        self._last_block_log = {}  # IP -> letzter Block-Zeitpunkt
        self._lock = threading.Lock()  # Thread-Sicherheit
        
        # Konfigurationsparameter
        self.time_window = timedelta(minutes=5)  # Analyse-Zeitfenster
        self.cleanup_interval = 300  # 5 Minuten
        self.max_connections = CONFIG.get('max_connections_per_ip', 30)
        self.scan_threshold = CONFIG.get('port_scan_threshold', 10)  # Ports/Minute
        self.failed_threshold = CONFIG.get('failed_login_threshold', 3)
        self.block_duration = CONFIG.get('block_duration_minutes', 60) * 60  # Sekunden
        
    def start_monitoring(self):
        """Startet die Netzwerk-Überwachung."""
        if self.monitoring:
            log_event("[NETWORK] Überwachung läuft bereits", "WARNING")
            return False
            
        try:
            self.monitoring = True
            # Starte Überwachungsthread
            self.monitor_thread = threading.Thread(
                target=self._monitor_loop, 
                name="NetworkMonitor",
                daemon=True
            )
            self.monitor_thread.start()
            
            # Starte Cleanup-Thread
            self.cleanup_thread = threading.Thread(
                target=self._cleanup_loop,
                name="NetworkCleanup",
                daemon=True
            )
            self.cleanup_thread.start()
            
            log_event(f"[NETWORK] Überwachung gestartet auf {CONFIG.get('network_interface', 'alle Schnittstellen')}")
            return True
            
        except Exception as e:
            log_event(f"[NETWORK] Fehler beim Starten: {str(e)}", "ERROR")
            self.monitoring = False
            return False
    
    def stop_monitoring(self):
        """
        Stoppt die Netzwerk-Überwachung sauber.
        
        Returns:
            bool: True wenn erfolgreich gestoppt, False bei Fehlern
        """
        if not self.monitoring:
            log_event("[NETWORK] Überwachung ist nicht aktiv", "WARNING")
            return False
            
        try:
            self.monitoring = False
            
            # Warte auf Threads
            if self.cleanup_thread and self.cleanup_thread.is_alive():
                self.cleanup_thread.join(timeout=5.0)
                
            if self.monitor_thread and self.monitor_thread.is_alive():
                self.monitor_thread.join(timeout=5.0)
                
            log_event("[NETWORK] Überwachung erfolgreich gestoppt")
            return True
            
        except Exception as e:
            log_event(f"[NETWORK] Fehler beim Stoppen: {str(e)}", "ERROR")
            return False
    
    def _cleanup_loop(self):
        """Bereinigt regelmäßig alte Einträge aus den Tracking-Datenstrukturen."""
        last_cleanup = time.time()
        
        while self.monitoring:
            try:
                current_time = time.time()
                
                # Führe regelmäßig eine Bereinigung durch
                if current_time - last_cleanup >= self.cleanup_interval:
                    with self._lock:
                        self._cleanup_old_entries()
                    last_cleanup = current_time
                
                # Kurze Pause, um CPU zu schonen
                time.sleep(1)
                
            except Exception as e:
                log_event(f"[NETWORK] Fehler in Cleanup-Loop: {str(e)}", "ERROR")
                time.sleep(5)  # Warte etwas länger bei Fehlern
    
    def _monitor_loop(self):
        """
        Haupt-Monitoring-Schleife.
        
        Überwacht kontinuierlich die Netzwerkaktivitäten und erkennt verdächtige Muster.
        """
        last_stats_time = time.time()
        stats_interval = 60  # Sekunden zwischen Statistik-Logs
        error_count = 0
        max_errors = 5  # Maximale Fehler vor Neustart
        
        while self.monitoring and error_count < max_errors:
            cycle_start = time.time()
            
            try:
                # 1. Netzwerkverbindungen überprüfen
                self._check_network_connections()
                
                # 2. Statistik-Protokollierung in regelmäßigen Abständen
                current_time = time.time()
                if current_time - last_stats_time >= stats_interval:
                    self._log_statistics()
                    last_stats_time = current_time
                
                # 3. Dynamische Anpassung der Wartezeit basierend auf der Auslastung
                cycle_time = time.time() - cycle_start
                sleep_time = max(0.1, 1.0 - cycle_time)  # Mindestens 100ms Pause
                
                # Bei hoher Auslastung länger schlafen
                if cycle_time > 0.5:  # Zyklus dauerte länger als 500ms
                    sleep_time = min(5.0, sleep_time * 2)  # Verdoppele die Pause, max 5s
                
                time.sleep(sleep_time)
                error_count = 0  # Zurücksetzen bei Erfolg
                
            except KeyboardInterrupt:
                log_event("[NETWORK] Überwachung durch Benutzer unterbrochen", "WARNING")
                self.monitoring = False
                break
                
            except Exception as e:
                error_count += 1
                log_event(
                    f"[NETWORK] Fehler in Monitor-Loop ({error_count}/{max_errors}): {str(e)}", 
                    "ERROR"
                )
                # Exponentielles Backoff bei wiederholten Fehlern
                time.sleep(min(5 * (2 ** error_count), 60))  # Max 60 Sekunden warten
        
        # Bei zu vielen Fehlern neu starten
        if error_count >= max_errors and self.monitoring:
            log_event("[NETWORK] Zu viele Fehler, starte Überwachung neu...", "ERROR")
            self.monitoring = False
            time.sleep(5)
            self.start_monitoring()
    
    def _cleanup_old_entries(self):
        """Bereinigt alte Einträge aus den Tracking-Datenstrukturen."""
        try:
            current_time = time.time()
            
            # Bereinige alte Verbindungsdaten
            for ip in list(self.connection_tracker.keys()):
                self.connection_tracker[ip] = [
                    ts for ts in self.connection_tracker[ip] 
                    if current_time - ts < self.time_window.total_seconds()
                ]
                if not self.connection_tracker[ip]:
                    del self.connection_tracker[ip]
            
            # Bereinige alte Port-Scan-Daten
            for ip in list(self.port_scan_tracker.keys()):
                if current_time - self.port_scan_tracker[ip].get('last_seen', 0) > 3600:  # 1 Stunde
                    del self.port_scan_tracker[ip]
            
            # Setze fehlgeschlagene Verbindungen zurück, die älter als 1 Stunde sind
            for ip in list(self.failed_connections.keys()):
                if current_time - self.failed_connections[ip].get('last_attempt', 0) > 3600:
                    del self.failed_connections[ip]
            
            # Entferne abgelaufene Blockierungen
            for ip in list(self._last_block_log.keys()):
                if self._last_block_log[ip] < current_time - self.block_duration:
                    del self._last_block_log[ip]
                    if ip in self.suspicious_ips:
                        self.suspicious_ips.remove(ip)
                        log_event(f"[NETWORK] IP {ip} wurde nach Ablauf der Blockdauer entsperrt")
        
        except Exception as e:
            log_event(f"[NETWORK] Fehler bei der Bereinigung: {str(e)}", "ERROR")
    
    def _get_active_connections(self):
        """Holt die aktuellen Netzwerkverbindungen."""
        try:
            connections = []
            for conn in psutil.net_connections():
                if conn.status == 'ESTABLISHED' and conn.raddr:
                    connections.append(conn)
            return connections
        except Exception as e:
            log_event(f"[NETWORK] Fehler beim Abrufen der Verbindungen: {str(e)}", "ERROR")
            return []
            
    def _is_local_or_private(self, ip):
        """Prüft, ob eine IP-Adresse lokal oder privat ist."""
        try:
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local
        except ValueError:
            return True
            
    def _analyze_connections(self):
        """Analysiert die aktiven Netzwerkverbindungen."""
        if not self.monitoring:
            return
            
        try:
            connections = self._get_active_connections()
            ip_connections = defaultdict(list)
            current_time = time.time()
            blocked_connections = 0
            
            for conn in connections:
                if not self.monitoring:  # Beende frühzeitig, falls gestoppt
                    break
                    
                try:
                    if not conn.raddr:  # Überspringe ausgehende Verbindungen
                        continue
                        
                    ip = conn.raddr.ip
                    port = conn.raddr.port
                    
                    # Überspringe lokale und private Adressen
                    if self._is_local_or_private(ip):
                        continue
                        
                    # Blockiere bekannte bösartige IPs
                    if ip in self.suspicious_ips:
                        blocked_connections += 1
                        continue
                        
                    ip_connections[ip].append({
                        'port': port,
                        'status': conn.status,
                        'timestamp': current_time
                    })
                    
                except Exception as conn_error:
                    log_event(f"[NETWORK] Fehler bei der Verbindungsanalyse: {str(conn_error)}", "ERROR")
            
            # Protokolliere die Anzahl blockierter Verbindungen
            if blocked_connections > 0:
                log_event(f"[BLOCK] {blocked_connections} Verbindungen von gesperrten IPs blockiert")
            
            # Analysiere jede IP
            for ip, conns in ip_connections.items():
                self._analyze_ip_behavior(ip, conns, current_time)
                
        except Exception as e:
            log_event(f"[NETWORK] Kritischer Fehler in _analyze_connections: {str(e)}", "ERROR")
    
    def _analyze_ip_behavior(self, ip: str, connections: List[Dict], timestamp: float):
        """Analysiert das Verhalten einer spezifischen IP."""
        try:
            # 1. Verbindungsanzahl prüfen
            if len(connections) > self.max_connections:
                self._detect_ddos_attack(ip, len(connections), timestamp)
            
            # 2. Port-Scanning erkennen
            ports = {conn.get('port') for conn in connections if conn.get('port')}
            if len(ports) > self.scan_threshold:
                self._detect_port_scan(ip, ports, timestamp)
            
            # 3. Fehlgeschlagene Verbindungen
            failed_conns = [c for c in connections if c.get('status') in ['CLOSE_WAIT', 'TIME_WAIT']]
            if len(failed_conns) > self.failed_threshold:
                self._detect_brute_force(ip, len(failed_conns), timestamp)
                
            # 4. Protokollanomalien überprüfen
            self._check_protocol_anomalies(ip)
            
        except Exception as e:
            log_event(f"[ANALYSE] Fehler bei der IP-Analyse ({ip}): {str(e)}", "ERROR")
    
    def _detect_ddos_attack(self, ip: str, connection_count: int, timestamp: float):
        """Erkennt einen möglichen DDoS-Angriff."""
        try:
            if connection_count > self.max_connections * 5:  # 5x der normalen Max-Verbindungen
                with self._lock:
                    self.suspicious_ips.add(ip)
                    self._last_block_log[ip] = time.time()
                
                log_msg = f"[DDOS] Möglicher DDoS-Angriff von {ip} - {connection_count} Verbindungen"
                log_event(log_msg, "CRITICAL")
                
                # Benachrichtigung senden
                try:
                    notifier.notify_attack(
                        ip_address=ip,
                        attack_type="DDOS",
                        details=f"{connection_count} gleichzeitige Verbindungen"
                    )
                except Exception as notify_error:
                    log_event(f"[BENACHRICHTIGUNG] Konnte DDoS nicht melden: {str(notify_error)}", "ERROR")
                
                # Speichere den Angriff in der Datenbank
                try:
                    db.log_attack(
                        source_ip=ip,
                        attack_type="DDOS",
                        severity="HIGH",
                        description=f"{connection_count} gleichzeitige Verbindungen"
                    )
                except Exception as db_error:
                    log_event(f"[DATENBANK] Konnte DDoS nicht protokollieren: {str(db_error)}", "ERROR")
                
                return True
            return False
                
        except Exception as e:
            log_event(f"[DDOS] Fehler bei der Erkennung: {str(e)}", "ERROR")
            return False
        
    def _handle_attack(self, ip, attack_type, details, severity=5):
        """
        Behandelt erkannte Angriffe mit verschiedenen Maßnahmen.
        
        Args:
            ip (str): Angreifer-IP
            attack_type (str): Art des Angriffs (z.B. "Port-Scan", "Brute-Force")
            details (str): Detaillierte Angaben zum Angriff
            severity (int): Schweregrad des Angriffs (1-10)
        """
        if not self.monitoring:
            return
                
        current_time = time.time()
            
        # Prüfe, ob diese IP bereits als Angreifer bekannt ist
        with self._lock:
            if ip in self.suspicious_ips:
                # Aktualisiere den letzten Angriffszeitpunkt
                self._last_block_log[ip] = current_time
                return
                
            # Füge zur Liste der bekannten Angreifer hinzu
            self.suspicious_ips.add(ip)
            self._last_block_log[ip] = current_time
            
        # Protokolliere den Angriff
        log_msg = (
            f"[ANGRIFF] {attack_type} von {ip} erkannt. "
            f"Schweregrad: {severity}/10. Details: {details}"
        )
        log_event(log_msg, "WARNING" if severity < 8 else "CRITICAL")
            
        try:
            # 1. Sende Benachrichtigung über alle konfigurierten Kanäle
            try:
                notifier.notify_attack(
                    ip=ip,
                    attack_type=attack_type,
                    details=details,
                    severity=severity,
                    timestamp=current_time
                )
            except Exception as notify_error:
                log_event(f"[BENACHRICHTIGUNG] Konnte Angriff nicht melden: {str(notify_error)}", "ERROR")
                
            # 2. Automatische Gegenmaßnahmen basierend auf Schweregrad
            self._apply_countermeasures(ip, attack_type, severity)
                
            # 3. Protokolliere den Vorfall in der Datenbank
            try:
                db.log_security_event(
                    event_type=f"attack_{attack_type.lower().replace('-', '_')}",
                    source_ip=ip,
                    details=details,
                    severity=severity
                )
            except Exception as db_error:
                log_event(
                    f"[DATENBANK] Konnte Angriff nicht protokollieren: {str(db_error)}",
                    "ERROR"
                )
                    
        except Exception as e:
            log_event(f"[ANGRIFF] Fehler bei der Angriffsbehandlung: {str(e)}", "ERROR")
    
    def _apply_countermeasures(self, ip, attack_type, severity):
        """
        Wendet automatische Gegenmaßnahmen basierend auf Angriffsart und Schweregrad an.
        
        Args:
            ip (str): Angreifer-IP
            attack_type (str): Art des Angriffs
            severity (int): Schweregrad (1-10)
        """
        if not CONFIG.get('auto_block_enabled', True):
            return
                
        try:
            from detection import attack_detector
            if not attack_detector:
                return
                    
            # Entscheide Maßnahmen basierend auf Schweregrad
            if severity >= 8:  # Kritische Angriffe
                # Sofortige Blockade
                attack_detector.blacklist_ip(
                    ip=ip,
                    reason=f"Kritischer Angriff: {attack_type}",
                    duration=timedelta(days=7)  # Längere Blockade für schwere Angriffe
                )
                log_msg = f"[SICHERHEIT] IP {ip} wurde dauerhaft gesperrt: {attack_type}"
                log_event(log_msg, "CRITICAL")
                    
            elif severity >= 5:  # Mittelschwere Angriffe
                # Temporäre Blockade
                attack_detector.blacklist_ip(
                    ip=ip,
                    reason=f"Angriff erkannt: {attack_type}",
                    duration=timedelta(hours=24)
                )
                log_msg = f"[SICHERHEIT] IP {ip} wurde für 24h gesperrt: {attack_type}"
                log_event(log_msg, "WARNING")
                    
            elif severity >= 3:  # Leichte Angriffe
                # Rate-Limiting anwenden
                attack_detector.rate_limit_ip(
                    ip=ip,
                    requests_per_minute=10,  # Max 10 Anfragen pro Minute
                    duration=timedelta(hours=1)
                )
                log_msg = f"[SICHERHEIT] Rate-Limiting für {ip} aktiviert: {attack_type}"
                log_event(log_msg, "INFO")
                
            # Protokolliere die getroffenen Maßnahmen
            try:
                db.log_security_event(
                    event_type="defense_action",
                    source_ip=ip,
                    details=f"Maßnahme ergriffen: {attack_type} (Schweregrad: {severity})",
                    severity=severity
                )
            except Exception as db_error:
                log_event(f"[DATENBANK] Konnte Verteidigungsmaßnahme nicht protokollieren: {str(db_error)}", "ERROR")
                    
        except ImportError:
            log_event("[SICHERHEIT] attack_detector-Modul nicht gefunden. Gegenmaßnahmen deaktiviert.", "ERROR")
        except Exception as e:
            log_event(f"[SICHERHEIT] Fehler bei Gegenmaßnahmen: {str(e)}", "ERROR")
    
    def _detect_port_scan(self, ip: str, ports: Set[int], timestamp: float):
        """Erkennt Port-Scanning-Aktivitäten."""
        try:
            if len(ports) > self.scan_threshold:
                log_msg = (
                    f"[PORT SCAN] Verdächtige Aktivität von {ip} - "
                    f"{len(ports)} verschiedene Ports gescannt"
                )
                log_event(log_msg, "WARNING")
                
                # Füge zur Liste der verdächtigen IPs hinzu
                with self._lock:
                    self.suspicious_ips.add(ip)
                    self._last_block_log[ip] = time.time()
                
                # Benachrichtigung senden
                try:
                    notifier.notify_attack(
                        ip_address=ip,
                        attack_type="Port Scan",
                        details=f"{len(ports)} verschiedene Ports gescannt",
                        severity=7
                    )
                except Exception as notify_error:
                    log_event(f"[BENACHRICHTIGUNG] Konnte Port-Scan nicht melden: {str(notify_error)}", "ERROR")
                
                return True
            return False
                
        except Exception as e:
            log_event(f"[PORT SCAN] Fehler bei der Erkennung: {str(e)}", "ERROR")
            return False
    
    def _detect_brute_force(self, ip: str, failed_attempts: int, timestamp: float):
        """Erkennt Brute-Force-Angriffe."""
        try:
            if failed_attempts > self.failed_threshold:
                log_msg = (
                    f"[BRUTE FORCE] Verdächtige Aktivität von {ip} - "
                    f"{failed_attempts} fehlgeschlagene Verbindungen"
                )
                log_event(log_msg, "WARNING")
                
                # Füge zur Liste der verdächtigen IPs hinzu
                with self._lock:
                    self.suspicious_ips.add(ip)
                    self._last_block_log[ip] = time.time()
                
                # Benachrichtigung senden
                try:
                    notifier.notify_attack(
                        ip_address=ip,
                        attack_type="Brute Force",
                        details=f"{failed_attempts} fehlgeschlagene Verbindungen",
                        severity=8
                    )
                except Exception as notify_error:
                    log_event(f"[BENACHRICHTIGUNG] Konnte Brute-Force nicht melden: {str(notify_error)}", "ERROR")
                
                return True
            return False
                
        except Exception as e:
            log_event(f"[BRUTE FORCE] Fehler bei der Erkennung: {str(e)}", "ERROR")
            return False
    
    def _check_protocol_anomalies(self, ip):
        """Erkennt Anomalien in den verwendeten Protokollen."""
        try:
            # Liste der bekannten verdächtigen Ports und deren Dienste
            suspicious_ports = {
                22: 'SSH',       # SSH auf nicht-Standard-Ports
                23: 'Telnet',    # Unsicheres Protokoll
                445: 'SMB',      # Oft für Angriffe genutzt
                3389: 'RDP',     # Remote Desktop
                1433: 'MSSQL',   # Microsoft SQL Server
                3306: 'MySQL',   # MySQL Datenbank
                5432: 'PostgreSQL',  # PostgreSQL Datenbank
                8080: 'HTTP-Alt',  # Alternativer HTTP-Port
                8443: 'HTTPS-Alt',  # Alternativer HTTPS-Port
                5900: 'VNC',     # VNC Remote Access
                27017: 'MongoDB'  # MongoDB Datenbank
            }
            
            # Überprüfe alle gescannten Ports dieser IP
            for port in self.port_scan_tracker.get(ip, set()):
                if port in suspicious_ports:
                    service = suspicious_ports[port]
                    self._handle_attack(
                        ip=ip,
                        attack_type="Verdächtiger Port-Zugriff",
                        details=f"Verdächtiger Zugriff auf {service} (Port {port})",
                        severity=6
                    )
                    
        except Exception as e:
            log_event(f"[PROTOKOLL] Fehler bei der Protokollanalyse: {str(e)}", "ERROR")
    
    def _log_statistics(self):
        """Protokolliert detaillierte Systemstatistiken."""
        try:
            current_time = time.time()
            time_window = 300  # 5 Minuten in Sekunden
                
            # Berechne Verbindungsstatistiken
            active_ips = 0
            total_connections = 0
            recent_connections = 0
                
            for ip, timestamps in self.connection_tracker.items():
                active_ips += 1
                total_connections += len(timestamps)
                recent_connections += sum(1 for ts in timestamps 
                                       if current_time - ts < time_window)
            
            # Erstelle Statistik-Objekt
            stats = {
                'timestamp': datetime.now().isoformat(),
                'tracked_ips': active_ips,
                'blocked_ips': len(self.suspicious_ips),
                'total_connections': total_connections,
                'recent_connections': f"{recent_connections} (letzte 5min)",
                'failed_logins': sum(self.failed_connections.values()),
                'port_scans': sum(1 for ports in self.port_scan_tracker.values() 
                            if len(ports) > self.scan_threshold)
            }
            
            # Protokolliere die Statistiken
            import json
            log_event(
                f"[STATS] Systemstatistiken: {json.dumps(stats, indent=2, default=str)}",
                "INFO"
            )
            
            return stats
            
        except Exception as e:
            log_event(f"[STATISTIK] Fehler bei der Statistik-Erfassung: {str(e)}", "ERROR")
            return {}
    
    def _count_blacklisted_ips(self) -> int:
        """Zählt aktuelle Blacklist-Einträge."""
        # Diese Methode würde normalerweise die Datenbank abfragen
        # Hier vereinfacht implementiert
        return len(self.suspicious_ips)
    
    def _track_connection_patterns(self, ip: str, connections: List[Dict], timestamp: float) -> Dict:
        """Analysiert Verbindungsmuster auf Anomalien."""
        try:
            # Zähle verschiedene Ports pro IP
            port_count = len(set(conn.get('port', 0) for conn in connections))
            
            # Erkenne Port-Scans
            if port_count > self.scan_threshold:
                return self._detect_port_scan(ip, {conn.get('port', 0) for conn in connections}, timestamp)
                
            # Erkenne fehlgeschlagene Verbindungen
            failed_count = sum(1 for conn in connections if conn.get('status') == 'failed')
            if failed_count > self.failed_threshold:
                return self._detect_brute_force(ip, failed_count, timestamp)
                
            return {}
            
        except Exception as e:
            log_event(f"[MUSTER] Fehler bei der Mustererkennung: {str(e)}", "ERROR")
            return {}
    
    def simulate_attack_detection(self) -> Dict:
        """Simuliert Angriffserkennung für Testzwecke."""
        import random
        from datetime import datetime
        
        # Simuliere verschiedene Angriffstypen
        attack_types = ["DDOS_ATTACK", "PORT_SCAN", "BRUTE_FORCE", "SUSPICIOUS_ACTIVITY"]
        fake_ips = ["203.0.113.1", "198.51.100.42", "192.0.2.123", "203.0.113.200"]
        
        attack_type = random.choice(attack_types)
        fake_ip = random.choice(fake_ips)
        
        # Simuliere Angriffsdaten
        if attack_type == "DDOS_ATTACK":
            connection_count = random.randint(51, 200)
            return self._detect_ddos_attack(fake_ip, connection_count, time.time())
        
        elif attack_type == "PORT_SCAN":
            scanned_ports = set(random.randint(1, 65535) for _ in range(random.randint(21, 100)))
            return self._detect_port_scan(fake_ip, scanned_ports, time.time())
        
        elif attack_type == "BRUTE_FORCE":
            failed_attempts = random.randint(6, 50)
            return self._detect_brute_force(fake_ip, failed_attempts, time.time())
        
        else:  # SUSPICIOUS_ACTIVITY
            # Simuliere verdächtige Verbindungsmuster
            connections = [
                {'port': random.randint(1, 65535), 'status': 'success' if random.random() > 0.3 else 'failed'}
                for _ in range(random.randint(50, 200))
            ]
            return self._track_connection_patterns(fake_ip, connections, time.time())

# Globale Monitor-Instanz
network_monitor = NetworkMonitor()

if __name__ == "__main__":
    network_monitor.start_monitoring()
    log_event("[NETWORK] Netzwerkmonitor wurde gestartet.", "INFO")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log_event("[NETWORK] Netzwerkmonitor wird beendet...", "INFO")
        network_monitor.stop_monitoring()
