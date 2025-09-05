# 🛡️ NetzDefender AI - Intelligenter Datenfilter für Training-Server
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🧠 Filtert sinnvolle von schlechten Daten für optimales KI-Lernen

import json
import hashlib
import time
import re
import ipaddress
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import threading
import sqlite3
import os

class IntelligentDataFilter:
    def __init__(self, config):
        self.config = config
        self.filter_db = "data_filter.db"
        self.learning_threshold = config.get('learning_threshold', 0.7)
        self.false_positive_threshold = config.get('false_positive_threshold', 0.3)
        
        # Datenqualitäts-Metriken
        self.data_quality_scores = {}
        self.ip_reputation_cache = {}
        self.pattern_frequency = defaultdict(int)
        self.false_positive_patterns = set()
        
        # Filter-Statistiken
        self.filter_stats = {
            "total_processed": 0,
            "accepted": 0,
            "rejected": 0,
            "false_positives": 0,
            "duplicates": 0,
            "low_quality": 0
        }
        
        self._init_filter_database()
        self._load_known_patterns()
    
    def _init_filter_database(self):
        """Initialisiert Filter-Datenbank."""
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        # Tabelle für Datenqualität
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS data_quality (
                data_hash TEXT PRIMARY KEY,
                source_ip TEXT,
                attack_type TEXT,
                confidence_score REAL,
                quality_score REAL,
                is_valid BOOLEAN,
                timestamp TEXT,
                features TEXT
            )
        ''')
        
        # Tabelle für IP-Reputation
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ip_reputation (
                ip_address TEXT PRIMARY KEY,
                reputation_score REAL,
                attack_count INTEGER,
                false_positive_count INTEGER,
                last_seen TEXT,
                is_whitelisted BOOLEAN
            )
        ''')
        
        # Tabelle für Angriffsmuster
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attack_patterns (
                pattern_hash TEXT PRIMARY KEY,
                pattern_type TEXT,
                pattern_data TEXT,
                frequency INTEGER,
                success_rate REAL,
                is_valid_pattern BOOLEAN,
                created TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_known_patterns(self):
        """Lädt bekannte Muster und False-Positive Patterns."""
        # Bekannte False-Positive Patterns
        self.false_positive_patterns = {
            # Normale Netzwerk-Aktivitäten
            "routine_dns_queries",
            "legitimate_http_requests", 
            "normal_ping_responses",
            "scheduled_backup_traffic",
            "antivirus_updates",
            "windows_updates",
            "browser_prefetch",
            "cdn_requests",
            
            # Interne Netzwerk-Kommunikation
            "internal_network_scans",
            "dhcp_requests",
            "arp_requests",
            "netbios_broadcasts",
            
            # Legitime Sicherheits-Tools
            "vulnerability_scanners",
            "network_monitoring_tools",
            "penetration_testing",
            "security_audits"
        }
        
        print(f"[FILTER] {len(self.false_positive_patterns)} False-Positive Patterns geladen")
    
    def filter_training_data(self, raw_data):
        """Hauptfilter-Funktion für Trainingsdaten."""
        self.filter_stats["total_processed"] += 1
        
        try:
            # 1. Basis-Validierung
            if not self._basic_validation(raw_data):
                self.filter_stats["rejected"] += 1
                return None, "Basis-Validierung fehlgeschlagen"
            
            # 2. Duplikate-Check
            data_hash = self._calculate_data_hash(raw_data)
            if self._is_duplicate(data_hash):
                self.filter_stats["duplicates"] += 1
                return None, "Duplikat erkannt"
            
            # 3. False-Positive Erkennung
            if self._is_false_positive(raw_data):
                self.filter_stats["false_positives"] += 1
                self._record_false_positive(raw_data)
                return None, "False-Positive erkannt"
            
            # 4. Datenqualitäts-Bewertung
            quality_score = self._calculate_quality_score(raw_data)
            if quality_score < self.learning_threshold:
                self.filter_stats["low_quality"] += 1
                return None, f"Qualität zu niedrig: {quality_score:.2f}"
            
            # 5. IP-Reputation Check
            if not self._check_ip_reputation(raw_data.get('source_ip')):
                self.filter_stats["rejected"] += 1
                return None, "IP-Reputation zu schlecht"
            
            # 6. Angriffsmuster-Validierung
            if not self._validate_attack_pattern(raw_data):
                self.filter_stats["rejected"] += 1
                return None, "Ungültiges Angriffsmuster"
            
            # 7. Daten für Training aufbereiten
            filtered_data = self._prepare_for_training(raw_data, quality_score)
            
            # 8. Erfolgreiche Filterung dokumentieren
            self._record_successful_filter(data_hash, raw_data, quality_score)
            self.filter_stats["accepted"] += 1
            
            return filtered_data, f"Akzeptiert (Qualität: {quality_score:.2f})"
            
        except Exception as e:
            print(f"[FILTER] Fehler beim Filtern: {e}")
            return None, f"Filter-Fehler: {str(e)}"
    
    def _basic_validation(self, data):
        """Grundlegende Datenvalidierung."""
        required_fields = ['timestamp', 'source_ip', 'attack_type', 'severity']
        
        # Prüfe erforderliche Felder
        for field in required_fields:
            if field not in data or not data[field]:
                return False
        
        # Validiere IP-Adresse
        try:
            ipaddress.ip_address(data['source_ip'])
        except ValueError:
            return False
        
        # Validiere Timestamp
        try:
            datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
        except ValueError:
            return False
        
        # Validiere Severity
        if data['severity'] not in ['low', 'medium', 'high', 'critical']:
            return False
        
        return True
    
    def _calculate_data_hash(self, data):
        """Berechnet Hash für Duplikate-Erkennung."""
        # Normalisiere Daten für Hash-Berechnung
        normalized = {
            'source_ip': data.get('source_ip', ''),
            'attack_type': data.get('attack_type', ''),
            'pattern': data.get('pattern', ''),
            'payload': data.get('payload', '')[:100]  # Nur erste 100 Zeichen
        }
        
        data_string = json.dumps(normalized, sort_keys=True)
        return hashlib.sha256(data_string.encode()).hexdigest()
    
    def _is_duplicate(self, data_hash):
        """Prüft auf Duplikate in der Datenbank."""
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM data_quality WHERE data_hash = ?', (data_hash,))
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    def _is_false_positive(self, data):
        """Erkennt False-Positive Meldungen."""
        attack_type = data.get('attack_type', '').lower()
        source_ip = data.get('source_ip', '')
        payload = data.get('payload', '').lower()
        
        # 1. Bekannte False-Positive Patterns
        for pattern in self.false_positive_patterns:
            if pattern in attack_type or pattern in payload:
                return True
        
        # 2. Interne IP-Adressen (oft False-Positives)
        try:
            ip = ipaddress.ip_address(source_ip)
            if ip.is_private and data.get('severity') == 'critical':
                # Kritische Angriffe von internen IPs sind oft False-Positives
                return True
        except ValueError:
            pass
        
        # 3. Zeitbasierte False-Positive Erkennung
        if self._is_time_based_false_positive(data):
            return True
        
        # 4. Payload-Analyse für False-Positives
        if self._analyze_payload_for_false_positives(payload):
            return True
        
        return False
    
    def _is_time_based_false_positive(self, data):
        """Erkennt zeitbasierte False-Positives."""
        try:
            timestamp = datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
            
            # Sehr alte Daten (>30 Tage) sind oft nicht mehr relevant
            if (datetime.now() - timestamp.replace(tzinfo=None)).days > 30:
                return True
            
            # Angriffe außerhalb der Geschäftszeiten von internen IPs
            source_ip = data.get('source_ip', '')
            if ipaddress.ip_address(source_ip).is_private:
                hour = timestamp.hour
                if hour < 6 or hour > 22:  # Außerhalb 6-22 Uhr
                    return True
                    
        except Exception:
            pass
        
        return False
    
    def _analyze_payload_for_false_positives(self, payload):
        """Analysiert Payload auf False-Positive Indikatoren."""
        false_positive_indicators = [
            'legitimate_request',
            'normal_traffic',
            'health_check',
            'monitoring',
            'backup',
            'update',
            'sync',
            'heartbeat',
            'ping',
            'test'
        ]
        
        payload_lower = payload.lower()
        for indicator in false_positive_indicators:
            if indicator in payload_lower:
                return True
        
        return False
    
    def _calculate_quality_score(self, data):
        """Berechnet Qualitätsscore für Trainingsdaten."""
        score = 0.0
        max_score = 10.0
        
        # 1. Vollständigkeit der Daten (2 Punkte)
        required_fields = ['timestamp', 'source_ip', 'attack_type', 'severity', 'payload']
        completeness = sum(1 for field in required_fields if data.get(field))
        score += (completeness / len(required_fields)) * 2.0
        
        # 2. IP-Reputation (2 Punkte)
        ip_score = self._get_ip_reputation_score(data.get('source_ip'))
        score += ip_score * 2.0
        
        # 3. Angriffsmuster-Klarheit (2 Punkte)
        pattern_score = self._analyze_attack_pattern_clarity(data)
        score += pattern_score * 2.0
        
        # 4. Severity-Konsistenz (1 Punkt)
        severity_score = self._check_severity_consistency(data)
        score += severity_score * 1.0
        
        # 5. Payload-Qualität (2 Punkte)
        payload_score = self._analyze_payload_quality(data.get('payload', ''))
        score += payload_score * 2.0
        
        # 6. Zeitliche Relevanz (1 Punkt)
        time_score = self._calculate_time_relevance(data.get('timestamp'))
        score += time_score * 1.0
        
        return min(score / max_score, 1.0)  # Normalisiert auf 0-1
    
    def _get_ip_reputation_score(self, ip_address):
        """Berechnet IP-Reputation Score."""
        if not ip_address:
            return 0.0
        
        # Cache-Check
        if ip_address in self.ip_reputation_cache:
            return self.ip_reputation_cache[ip_address]
        
        # Datenbank-Check
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        cursor.execute('SELECT reputation_score FROM ip_reputation WHERE ip_address = ?', (ip_address,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            score = result[0]
        else:
            # Neue IP - Basis-Score basierend auf IP-Typ
            try:
                ip = ipaddress.ip_address(ip_address)
                if ip.is_private:
                    score = 0.3  # Interne IPs haben niedrigeren Score
                elif ip.is_loopback:
                    score = 0.1  # Loopback sehr niedrig
                else:
                    score = 0.7  # Externe IPs höherer Score
            except ValueError:
                score = 0.0
        
        self.ip_reputation_cache[ip_address] = score
        return score
    
    def _analyze_attack_pattern_clarity(self, data):
        """Analysiert Klarheit des Angriffsmusters."""
        attack_type = data.get('attack_type', '').lower()
        payload = data.get('payload', '')
        
        # Bekannte klare Angriffsmuster
        clear_patterns = {
            'sql_injection': ['select', 'union', 'drop', 'insert', 'delete'],
            'xss': ['script', 'javascript', 'onerror', 'onload'],
            'ddos': ['flood', 'amplification', 'volumetric'],
            'port_scan': ['nmap', 'scan', 'probe'],
            'brute_force': ['login', 'password', 'auth', 'credential']
        }
        
        if attack_type in clear_patterns:
            indicators = clear_patterns[attack_type]
            matches = sum(1 for indicator in indicators if indicator in payload.lower())
            return min(matches / len(indicators), 1.0)
        
        return 0.5  # Unbekannte Angriffe bekommen mittleren Score
    
    def _check_severity_consistency(self, data):
        """Prüft Konsistenz zwischen Severity und Angriffstyp."""
        severity = data.get('severity', '').lower()
        attack_type = data.get('attack_type', '').lower()
        
        # Erwartete Severity für Angriffstypen
        expected_severity = {
            'ddos': ['high', 'critical'],
            'sql_injection': ['high', 'critical'],
            'ransomware': ['critical'],
            'data_breach': ['critical'],
            'port_scan': ['low', 'medium'],
            'ping_sweep': ['low'],
            'reconnaissance': ['low', 'medium']
        }
        
        if attack_type in expected_severity:
            if severity in expected_severity[attack_type]:
                return 1.0
            else:
                return 0.3  # Inkonsistente Severity
        
        return 0.7  # Unbekannte Angriffe
    
    def _analyze_payload_quality(self, payload):
        """Analysiert Qualität der Payload-Daten."""
        if not payload:
            return 0.0
        
        score = 0.0
        
        # Länge der Payload
        if len(payload) > 50:
            score += 0.3
        if len(payload) > 200:
            score += 0.2
        
        # Strukturierte Daten
        try:
            json.loads(payload)
            score += 0.3  # JSON-strukturierte Payloads sind besser
        except:
            pass
        
        # Hexadezimale oder Base64 Daten
        if re.match(r'^[0-9a-fA-F]+$', payload) or re.match(r'^[A-Za-z0-9+/=]+$', payload):
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_time_relevance(self, timestamp_str):
        """Berechnet zeitliche Relevanz."""
        if not timestamp_str:
            return 0.0
        
        try:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            age_days = (datetime.now() - timestamp.replace(tzinfo=None)).days
            
            if age_days <= 1:
                return 1.0  # Sehr aktuell
            elif age_days <= 7:
                return 0.8  # Letzte Woche
            elif age_days <= 30:
                return 0.6  # Letzter Monat
            else:
                return 0.3  # Älter
                
        except Exception:
            return 0.0
    
    def _check_ip_reputation(self, ip_address):
        """Prüft IP-Reputation für Training."""
        if not ip_address:
            return False
        
        reputation_score = self._get_ip_reputation_score(ip_address)
        return reputation_score >= 0.3  # Mindest-Reputation für Training
    
    def _validate_attack_pattern(self, data):
        """Validiert Angriffsmuster."""
        attack_type = data.get('attack_type', '')
        payload = data.get('payload', '')
        
        # Sehr generische oder unspezifische Angriffe ablehnen
        generic_attacks = ['unknown', 'suspicious', 'anomaly', 'generic']
        if any(generic in attack_type.lower() for generic in generic_attacks):
            return False
        
        # Angriffe ohne Payload sind oft nicht lehrreich
        if not payload or len(payload) < 10:
            return False
        
        return True
    
    def _prepare_for_training(self, raw_data, quality_score):
        """Bereitet gefilterte Daten für Training auf."""
        training_data = {
            'timestamp': raw_data.get('timestamp'),
            'source_ip': raw_data.get('source_ip'),
            'attack_type': raw_data.get('attack_type'),
            'severity': raw_data.get('severity'),
            'payload': raw_data.get('payload'),
            'quality_score': quality_score,
            'features': self._extract_features(raw_data),
            'labels': self._generate_labels(raw_data),
            'metadata': {
                'filtered_at': datetime.now().isoformat(),
                'filter_version': '2025.1.0',
                'confidence': quality_score
            }
        }
        
        return training_data
    
    def _extract_features(self, data):
        """Extrahiert Features für ML-Training."""
        features = {
            'ip_type': 'private' if ipaddress.ip_address(data['source_ip']).is_private else 'public',
            'payload_length': len(data.get('payload', '')),
            'attack_category': self._categorize_attack(data.get('attack_type', '')),
            'time_of_day': datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00')).hour,
            'severity_numeric': {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}.get(data.get('severity'), 0)
        }
        
        return features
    
    def _generate_labels(self, data):
        """Generiert Labels für supervised Learning."""
        return {
            'is_malicious': True,  # Alle gefilterten Daten sind als malicious markiert
            'attack_type': data.get('attack_type'),
            'severity_level': data.get('severity'),
            'requires_blocking': data.get('severity') in ['high', 'critical']
        }
    
    def _categorize_attack(self, attack_type):
        """Kategorisiert Angriffe für besseres Learning."""
        categories = {
            'network': ['ddos', 'port_scan', 'ping_sweep'],
            'web': ['sql_injection', 'xss', 'csrf'],
            'malware': ['ransomware', 'trojan', 'virus'],
            'intrusion': ['brute_force', 'privilege_escalation'],
            'reconnaissance': ['scanning', 'enumeration', 'fingerprinting']
        }
        
        attack_lower = attack_type.lower()
        for category, attacks in categories.items():
            if any(attack in attack_lower for attack in attacks):
                return category
        
        return 'other'
    
    def _record_successful_filter(self, data_hash, raw_data, quality_score):
        """Dokumentiert erfolgreiche Filterung."""
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO data_quality 
            (data_hash, source_ip, attack_type, confidence_score, quality_score, is_valid, timestamp, features)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data_hash,
            raw_data.get('source_ip'),
            raw_data.get('attack_type'),
            raw_data.get('confidence', 0.0),
            quality_score,
            True,
            datetime.now().isoformat(),
            json.dumps(self._extract_features(raw_data))
        ))
        
        conn.commit()
        conn.close()
    
    def _record_false_positive(self, data):
        """Dokumentiert False-Positive für zukünftige Filterung."""
        pattern = f"{data.get('attack_type', '')}_{data.get('source_ip', '')}"
        self.false_positive_patterns.add(pattern)
        
        # Aktualisiere IP-Reputation
        self._update_ip_reputation(data.get('source_ip'), is_false_positive=True)
    
    def _update_ip_reputation(self, ip_address, is_false_positive=False):
        """Aktualisiert IP-Reputation basierend auf Feedback."""
        if not ip_address:
            return
        
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        # Hole aktuelle Reputation
        cursor.execute('SELECT reputation_score, false_positive_count FROM ip_reputation WHERE ip_address = ?', (ip_address,))
        result = cursor.fetchone()
        
        if result:
            current_score, fp_count = result
            if is_false_positive:
                new_score = max(0.0, current_score - 0.1)  # Reduziere Score
                fp_count += 1
            else:
                new_score = min(1.0, current_score + 0.05)  # Erhöhe Score leicht
            
            cursor.execute('''
                UPDATE ip_reputation 
                SET reputation_score = ?, false_positive_count = ?, last_seen = ?
                WHERE ip_address = ?
            ''', (new_score, fp_count, datetime.now().isoformat(), ip_address))
        else:
            # Neue IP
            initial_score = 0.2 if is_false_positive else 0.7
            cursor.execute('''
                INSERT INTO ip_reputation 
                (ip_address, reputation_score, attack_count, false_positive_count, last_seen, is_whitelisted)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (ip_address, initial_score, 0, 1 if is_false_positive else 0, datetime.now().isoformat(), False))
        
        conn.commit()
        conn.close()
        
        # Cache aktualisieren
        self.ip_reputation_cache[ip_address] = new_score if 'new_score' in locals() else initial_score
    
    def get_filter_statistics(self):
        """Gibt Filter-Statistiken zurück."""
        total = self.filter_stats["total_processed"]
        if total == 0:
            return self.filter_stats
        
        stats = self.filter_stats.copy()
        stats["acceptance_rate"] = (stats["accepted"] / total) * 100
        stats["rejection_rate"] = (stats["rejected"] / total) * 100
        stats["false_positive_rate"] = (stats["false_positives"] / total) * 100
        
        return stats
    
    def optimize_filter_parameters(self):
        """Optimiert Filter-Parameter basierend auf Feedback."""
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        # Analysiere erfolgreiche vs. abgelehnte Daten
        cursor.execute('SELECT AVG(quality_score) FROM data_quality WHERE is_valid = 1')
        avg_accepted_quality = cursor.fetchone()[0] or 0.7
        
        # Passe Threshold an
        if avg_accepted_quality > 0.8:
            self.learning_threshold = min(0.9, self.learning_threshold + 0.05)
        elif avg_accepted_quality < 0.6:
            self.learning_threshold = max(0.5, self.learning_threshold - 0.05)
        
        conn.close()
        
        print(f"[FILTER] Threshold angepasst auf: {self.learning_threshold:.2f}")

# Filter-Management API
class DataFilterAPI:
    def __init__(self, data_filter):
        self.filter = data_filter
    
    def filter_data(self, raw_data):
        """API-Endpoint für Datenfilterung."""
        filtered_data, message = self.filter.filter_training_data(raw_data)
        return {
            "success": filtered_data is not None,
            "message": message,
            "data": filtered_data,
            "quality_score": filtered_data.get('quality_score') if filtered_data else 0.0
        }
    
    def get_statistics(self):
        """API-Endpoint für Filter-Statistiken."""
        return self.filter.get_filter_statistics()
    
    def optimize_parameters(self):
        """API-Endpoint für Parameter-Optimierung."""
        self.filter.optimize_filter_parameters()
        return {"success": True, "message": "Parameter optimiert"}

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "learning_threshold": 0.7,
        "false_positive_threshold": 0.3
    }
    
    data_filter = IntelligentDataFilter(config)
    
    # Test-Daten
    test_data = {
        "timestamp": "2025-01-01T10:30:00Z",
        "source_ip": "192.168.1.100",
        "attack_type": "sql_injection",
        "severity": "high",
        "payload": "SELECT * FROM users WHERE id=1 UNION SELECT password FROM admin",
        "confidence": 0.95
    }
    
    # Filtere Daten
    filtered, message = data_filter.filter_training_data(test_data)
    print(f"Filter-Ergebnis: {message}")
    if filtered:
        print(f"Qualitätsscore: {filtered['quality_score']:.2f}")
    
    # Statistiken
    stats = data_filter.get_filter_statistics()
    print(f"Filter-Statistiken: {stats}")
