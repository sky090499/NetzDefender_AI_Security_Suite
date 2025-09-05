# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import os
import time
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import ipaddress
from typing import Dict, List, Any, Optional

class AttackDetector:
    """Erkennt Angriffe basierend auf einfachen Regeln und verwaltet die Blacklist."""
    
    def __init__(self, config):
        """Initialisiert den Angriffsdetektor.
        
        Args:
            config (dict): Konfigurationsparameter
        """
        self.config = config
        self.request_counts = defaultdict(int)  # Zählt Anfragen pro IP
        self.last_reset = time.time()
        
        # Dateipfade
        base_dir = Path(__file__).parent.parent
        self.blacklist_file = base_dir / 'detection' / 'blacklist_ips.txt'
        self.patterns_file = base_dir / 'training' / 'patterns' / 'attack_patterns.json'
        self.log_file = base_dir / 'logs' / 'detection.log'
        
        # Lade bekannte Angriffsmuster
        self.attack_patterns: List[Dict[str, Any]] = []
        self._load_attack_patterns()
        
        # Erstelle benötigte Verzeichnisse
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Standardwerte für Angriffserkennung
        self.max_requests_per_minute = config.get('max_requests_per_minute', 100)
        self.attack_window_seconds = config.get('attack_window_seconds', 60)
        
        # Initialisiere Blacklist
        self.blacklisted_ips = set()
        self.refresh_blacklist()
        
        # Initialisiere ML-System
        self.ml_system = None
        self._initialize_ml_system()
        
        # Initialisiere Threat Intelligence System
        self.threat_intelligence = None
        self._initialize_threat_intelligence()
        
        # Protokolliere geladene Konfiguration
        self._log(f"Blacklist mit {len(self.blacklisted_ips)} Einträgen geladen")
        self._log(f"{len(self.attack_patterns)} Angriffsmuster geladen")
        
        # Protokolliere ML-Status
        if self.ml_system:
            ml_info = self.ml_system.get_model_info()
            self._log(f"ML-System initialisiert: {ml_info.get('status', 'Unbekannt')}")
        else:
            self._log("ML-System nicht verfügbar")
        
        # Protokolliere Threat Intelligence Status
        if self.threat_intelligence:
            self._log("Threat Intelligence System initialisiert")
        else:
            self._log("Threat Intelligence System nicht verfügbar")
    
    def _initialize_ml_system(self):
        """Initialisiert das ML-System."""
        try:
            from core.ml_fallback import MLManager
            self.ml_system = MLManager(self.config)
            self._log("ML-System erfolgreich initialisiert")
        except Exception as e:
            self._log(f"Fehler bei ML-System-Initialisierung: {e}")
            self.ml_system = None
    
    def _initialize_threat_intelligence(self):
        """Initialisiert das Threat Intelligence System."""
        try:
            from core.threat_intelligence import ThreatIntelligenceManager
            self.threat_intelligence = ThreatIntelligenceManager(self.config)
            self._log("Threat Intelligence System erfolgreich initialisiert")
        except Exception as e:
            self._log(f"Fehler bei Threat Intelligence Initialisierung: {e}")
            self.threat_intelligence = None
    
    def refresh_blacklist(self):
        """Lädt die Blacklist neu aus der Datei."""
        try:
            if os.path.exists(self.blacklist_file):
                # Öffne die Datei mit UTF-8-SIG, um BOM zu handhaben
                with open(self.blacklist_file, 'r', encoding='utf-8-sig') as f:
                    new_blacklist = set()
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):  # Ignoriere Leerzeilen und Kommentare
                            # Entferne alle nicht-druckbaren Zeichen
                            line = ''.join(char for char in line if char.isprintable())
                            if not line:
                                continue
                                
                            try:
                                # Validiere und normalisiere jede IP
                                ip_obj = ipaddress.ip_address(line)
                                new_blacklist.add(str(ip_obj))
                            except ValueError as e:
                                self._log(f"Ungültige IP in Blacklist: {repr(line)} - Fehler: {e}")
                    
                    # Prüfe auf Änderungen
                    added = new_blacklist - self.blacklisted_ips
                    removed = self.blacklisted_ips - new_blacklist
                    
                    self.blacklisted_ips = new_blacklist
                    
                    # Protokolliere Änderungen
                    if added:
                        self._log(f"Neue IPs zur Blacklist hinzugefügt: {', '.join(added)}")
                    if removed:
                        self._log(f"IPs aus der Blacklist entfernt: {', '.join(removed)}")
                    
                    return True
            return False
        except Exception as e:
            self._log(f"Fehler beim Aktualisieren der Blacklist: {e}")
            return False
    
    def _save_blacklist(self):
        """Speichert die aktuelle Blacklist in die Datei."""
        try:
            with open(self.blacklist_file, 'w') as f:
                f.write("# Blacklist IP-Adressen\n")
                f.write("# Diese Datei wird automatisch verwaltet\n\n")
                for ip in sorted(self.blacklisted_ips):
                    f.write(f"{ip}\n")
        except Exception as e:
            self._log(f"Fehler beim Speichern der Blacklist: {e}")
    
    def _load_attack_patterns(self):
        """Lädt bekannte Angriffsmuster aus der Datei."""
        try:
            if self.patterns_file.exists():
                with open(self.patterns_file, 'r', encoding='utf-8') as f:
                    self.attack_patterns = json.load(f)
                self._log(f"{len(self.attack_patterns)} Angriffsmuster geladen")
            else:
                self._log("Keine Angriffsmuster-Datei gefunden")
        except Exception as e:
            self._log(f"Fehler beim Laden der Angriffsmuster: {e}")
            self.attack_patterns = []
    
    def refresh_attack_patterns(self):
        """Aktualisiert die Angriffsmuster von der Datei."""
        old_count = len(self.attack_patterns)
        self._load_attack_patterns()
        new_count = len(self.attack_patterns)
        
        if new_count > old_count:
            self._log(f"{new_count - old_count} neue Angriffsmuster geladen")
    
    def _contains_sql_injection(self, data: str) -> bool:
        """Prüft auf SQL-Injection-Muster."""
        sql_keywords = [
            'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'DROP', 'UNION', 'OR 1=1',
            '--', ';--', '/*', '*/', '@@', 'char(', 'nchar(', 'exec(', 'sp_', 'xp_'
        ]
        data = data.upper()
        return any(keyword in data for keyword in sql_keywords)
    
    def _contains_xss(self, data: str) -> bool:
        """Prüft auf XSS-Muster."""
        xss_patterns = [
            '<script>', '</script>', 'javascript:', 'onerror=', 'onload=',
            'onclick=', 'onmouseover=', 'eval\(', 'document\.', 'window\.',
            'alert\(', 'prompt\(', 'confirm\('
        ]
        data = data.lower()
        return any(pattern in data for pattern in xss_patterns)
    
    def _matches_pattern(self, ip: str, connection_data: dict, pattern: dict) -> bool:
        """Prüft, ob die Verbindungsdaten zu einem bestimmten Muster passen."""
        try:
            pattern_type = pattern.get('type', '')
            
            # Prüfe Port-Scan Muster
            if pattern_type == 'port_scan':
                if 'ports' in connection_data and 'ports' in pattern:
                    scanned_ports = set(connection_data['ports'])
                    pattern_ports = set(pattern['ports'])
                    
                    # Mindestens 3 Ports müssen übereinstimmen
                    return len(scanned_ports & pattern_ports) >= 3
            
            # Prüfe DDoS Muster
            elif pattern_type == 'ddos':
                if 'packet_rate' in connection_data:
                    return connection_data['packet_rate'] > pattern.get('packet_rate', 1000)
            
            # Prüfe Brute-Force Muster
            elif pattern_type.startswith('bruteforce_'):
                if 'failed_attempts' in connection_data:
                    return connection_data['failed_attempts'] > pattern.get('failed_attempts', 5)
            
            # Prüfe SQL-Injection Muster
            elif pattern_type == 'sql_injection':
                if 'payload' in connection_data and isinstance(connection_data['payload'], str):
                    return self._contains_sql_injection(connection_data['payload'])
                elif 'request_data' in connection_data and isinstance(connection_data['request_data'], str):
                    return self._contains_sql_injection(connection_data['request_data'])
            
            # Prüfe XSS Muster
            elif pattern_type == 'xss':
                if 'payload' in connection_data and isinstance(connection_data['payload'], str):
                    return self._contains_xss(connection_data['payload'])
                elif 'request_data' in connection_data and isinstance(connection_data['request_data'], str):
                    return self._contains_xss(connection_data['request_data'])
            
            # Prüfe auf generische Angriffsindikatoren
            if 'indicators' in pattern and isinstance(connection_data.get('request_data'), str):
                data = connection_data['request_data'].lower()
                indicators = [i.lower() for i in pattern['indicators']]
                return any(indicator in data for indicator in indicators)
            
            return False
            
        except Exception as e:
            self._log(f"Fehler beim Prüfen des Musters: {e}")
            return False
    
    def _log(self, message):
        """Schreibt eine Nachricht in die Log-Datei.
        
        Args:
            message (str): Die zu protokollierende Nachricht
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] {message}\n"
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
            
            # Gib die Nachricht auch in der Konsole aus, wenn Debug aktiviert ist
            if self.config.get('debug_mode', False):
                print(f"[DETECTION] {log_entry}", end='')
        except Exception as e:
            print(f"[FEHLER] Protokollierung fehlgeschlagen: {e}")
    
    def is_blacklisted(self, ip):
        """Überprüft, ob eine IP-Adresse in der Blacklist ist.
        
        Args:
            ip (str): Die zu überprüfende IP-Adresse
            
        Returns:
            bool: True, wenn die IP gesperrt ist, sonst False
        """
        return ip in self.blacklisted_ips
    
    def _reset_counters(self):
        """Setzt die Zähler für die Angriffserkennung zurück."""
        current_time = time.time()
        if current_time - self.last_reset > self.attack_window_seconds:
            self.request_counts.clear()
            self.last_reset = current_time
    
    def detect_attack(self, ip: str, connection_data: dict) -> Optional[dict]:
        """Analysiert Verbindungsdaten auf Angriffsmerkmale.
        
        Args:
            ip: Die zu überprüfende IP-Adresse
            connection_data: Dictionary mit Verbindungsdaten
            
        Returns:
            Optional[dict]: Angriffsdaten, falls ein Angriff erkannt wurde, sonst None
        """
        # Prüfe auf bekannte Muster
        for pattern in self.attack_patterns:
            if self._matches_pattern(ip, connection_data, pattern):
                return {
                    'type': pattern['type'],
                    'severity': pattern.get('severity', 'medium'),
                    'confidence': pattern.get('confidence', 0.7),
                    'description': pattern.get('description', 'Unbekannter Angriffstyp'),
                    'source_ip': ip,
                    'timestamp': datetime.now().isoformat()
                }
        
        # Prüfe auf bekannte Muster
        for pattern in self.attack_patterns:
            if self._matches_pattern(ip, connection_data, pattern):
                return {
                    'type': pattern['type'],
                    'severity': pattern.get('severity', 'medium'),
                    'confidence': pattern.get('confidence', 0.7),
                    'description': pattern.get('description', 'Unbekannter Angriffstyp'),
                    'source_ip': ip,
                    'timestamp': datetime.now().isoformat()
                }
        
        # Prüfe auf Blacklist
        if self.is_blacklisted(ip):
            return {
                'type': 'blacklist',
                'severity': 'high',
                'confidence': 1.0,
                'description': 'IP ist in der Blacklist',
                'source_ip': ip,
                'timestamp': datetime.now().isoformat()
            }
        
        # ML-basierte Anomalie-Erkennung
        if self.ml_system:
            ml_result = self._ml_detection(ip, connection_data)
            if ml_result:
                return ml_result
        
        # Threat Intelligence Analyse
        if self.threat_intelligence:
            threat_result = self._threat_intelligence_analysis(ip, connection_data)
            if threat_result:
                return threat_result
        
        # Setze Zähler zurück, falls nötig
        self._reset_counters()
        
        # Zähle Anfragen pro IP
        self.request_counts[ip] += 1
    
    def _ml_detection(self, ip: str, connection_data: dict) -> Optional[dict]:
        """Führt ML-basierte Anomalie-Erkennung durch."""
        try:
            if not self.ml_system:
                return None
            
            # Bereite Netzwerkdaten für ML vor
            network_data = {
                'requests_per_minute': self.request_counts.get(ip, 0),
                'avg_connection_time': connection_data.get('duration', 0),
                'data_size_kb': connection_data.get('data_size', 0) / 1024 if connection_data.get('data_size') else 0,
                'ports': [connection_data.get('port', 0)],
                'source_ips': [ip],
                'packet_rate': connection_data.get('packet_count', 0),
                'connection_count': 1,
                'timestamps': [time.time()],
                'protocols': [connection_data.get('protocol', 'unknown')]
            }
            
            # ML-Anomalie-Erkennung
            is_anomaly, anomaly_score, explanation = self.ml_system.detect_anomaly(network_data)
            
            if is_anomaly and anomaly_score > 0.7:  # Hohe Konfidenz
                return {
                    'type': 'ml_anomaly',
                    'severity': 'medium' if anomaly_score < 0.9 else 'high',
                    'confidence': anomaly_score,
                    'description': f'ML-Erkennung: {explanation}',
                    'source_ip': ip,
                    'timestamp': datetime.now().isoformat(),
                    'ml_score': anomaly_score,
                    'ml_explanation': explanation
                }
            
            return None
            
        except Exception as e:
            self._log(f"Fehler bei ML-Erkennung: {e}")
            return None
    
    def _threat_intelligence_analysis(self, ip: str, connection_data: dict) -> Optional[dict]:
        """Führt Threat Intelligence Analyse durch."""
        try:
            if not self.threat_intelligence:
                return None
            
            # Erstelle Erkennungsdaten für Threat Intelligence
            detection_data = {
                'type': connection_data.get('type', 'unknown'),
                'source_ip': ip,
                'destination_ip': connection_data.get('destination_ip', ''),
                'ports': [connection_data.get('port', 0)],
                'protocols': [connection_data.get('protocol', 'unknown')],
                'payload': connection_data.get('payload', ''),
                'behavior': connection_data.get('behavior', []),
                'timing': {'timestamp': time.time()},
                'volume': self.request_counts.get(ip, 0),
                'patterns': connection_data.get('patterns', [])
            }
            
            # Führe MITRE ATT&CK Klassifikation durch
            mitre_classification = self.threat_intelligence.analyze_detection(detection_data)
            
            # Prüfe auf bekannte Bedrohungsindikatoren
            threat_intel = self.threat_intelligence.get_intelligence(ip, 'ip')
            
            # Erstelle Threat Intelligence Ergebnis
            if mitre_classification.get('mitre_techniques') or threat_intel:
                return {
                    'type': 'threat_intelligence',
                    'severity': mitre_classification.get('severity', 'medium'),
                    'confidence': mitre_classification.get('confidence', 0.0),
                    'description': f'Threat Intelligence: {len(mitre_classification.get("mitre_techniques", []))} MITRE-Techniken erkannt',
                    'source_ip': ip,
                    'timestamp': datetime.now().isoformat(),
                    'mitre_classification': mitre_classification,
                    'threat_intelligence': threat_intel.to_dict() if threat_intel else None,
                    'attack_chain': mitre_classification.get('attack_chain', []),
                    'recommendations': mitre_classification.get('recommendations', [])
                }
            
            return None
            
        except Exception as e:
            self._log(f"Fehler bei Threat Intelligence Analyse: {e}")
            return None
        
        # Regel 1: Zu viele Anfragen in kurzer Zeit
        if self.request_counts[ip] > self.max_requests_per_minute:
            attack_type = f"Möglicher DoS-Angriff: {self.request_counts[ip]} Anfragen in {self.attack_window_seconds}s"
            self._log(f"Angriff erkannt von {ip}: {attack_type}")
            self.add_to_blacklist(ip, attack_type)
            return True, attack_type
        
        # Hier können weitere Erkennungsregeln hinzugefügt werden
        # z.B. spezifische Muster in den Anfragedaten
        
        return False, ""
    
    def add_to_blacklist(self, ip, reason=""):
        """Fügt eine IP zur Blacklist hinzu.
        
        Args:
            ip (str): Die zu sperrende IP-Adresse
            reason (str): Grund für die Sperrung
            
        Returns:
            bool: True, wenn die IP hinzugefügt wurde, sonst False
        """
        try:
            # Validiere die IP-Adresse
            ip_obj = ipaddress.ip_address(ip)
            ip = str(ip_obj)  # Normalisiere die IP-Darstellung
            
            if ip not in self.blacklisted_ips:
                self.blacklisted_ips.add(ip)
                self._save_blacklist()
                self._log(f"IP {ip} wurde zur Blacklist hinzugefügt. Grund: {reason}")
                
                # Sende einen Alert über die Blockierung
                from core.alert_system import alert_system
                alert_system.send_alert(
                    type="BLOCK",
                    title=f"IP-Adresse blockiert: {ip}",
                    message=f"Die IP {ip} wurde zur Blacklist hinzugefügt. Grund: {reason or 'Manuell hinzugefügt'}",
                    severity="HIGH",
                    source_ip=ip
                )
                
                return True
            return False
        except ValueError as e:
            self._log(f"Ungültige IP-Adresse '{ip}': {e}")
            return False
    
    def remove_from_blacklist(self, ip):
        """Entfernt eine IP von der Blacklist.
        
        Args:
            ip (str): Die zu entsperrende IP-Adresse
            
        Returns:
            bool: True, wenn die IP entfernt wurde, sonst False
        """
        if ip in self.blacklisted_ips:
            self.blacklisted_ips.remove(ip)
            self._save_blacklist()
            self._log(f"IP {ip} wurde von der Blacklist entfernt.")
            return True
        return False
    
    def get_blacklist(self):
        """Gibt die aktuelle Blacklist zurück.
        
        Returns:
            list: Liste der gesperrten IP-Adressen
        """
        return sorted(self.blacklisted_ips)
