# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Threat Intelligence System für NetzDefender AI
MITRE ATT&CK Framework Integration
"""

import json
import requests
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
from dataclasses import dataclass
from enum import Enum

class AttackTactic(Enum):
    """MITRE ATT&CK Taktiken."""
    RECONNAISSANCE = "TA0043"
    RESOURCE_DEVELOPMENT = "TA0042"
    INITIAL_ACCESS = "TA0001"
    EXECUTION = "TA0002"
    PERSISTENCE = "TA0003"
    PRIVILEGE_ESCALATION = "TA0004"
    DEFENSE_EVASION = "TA0005"
    CREDENTIAL_ACCESS = "TA0006"
    DISCOVERY = "TA0007"
    LATERAL_MOVEMENT = "TA0008"
    COLLECTION = "TA0009"
    COMMAND_AND_CONTROL = "TA0011"
    EXFILTRATION = "TA0010"
    IMPACT = "TA0040"

class AttackTechnique(Enum):
    """Wichtige MITRE ATT&CK Techniken."""
    # Reconnaissance
    ACTIVE_SCANNING = "T1595"
    PORT_SCAN = "T1595.001"
    VULNERABILITY_SCAN = "T1595.002"
    
    # Initial Access
    PHISHING = "T1566"
    EXPLOIT_PUBLIC_FACING_APPLICATION = "T1190"
    VALID_ACCOUNTS = "T1078"
    
    # Execution
    COMMAND_AND_SCRIPTING_INTERPRETER = "T1059"
    USER_EXECUTION = "T1204"
    
    # Persistence
    SCHEDULED_TASK_JOB = "T1053"
    REGISTRY_RUN_KEYS = "T1547.001"
    
    # Privilege Escalation
    PROCESS_INJECTION = "T1055"
    ACCESS_TOKEN_MANIPULATION = "T1134"
    
    # Defense Evasion
    PROCESS_HOLLOWING = "T1055.012"
    CODE_INJECTION = "T1055.002"
    
    # Credential Access
    BRUTE_FORCE = "T1110"
    KEYLOGGING = "T1056"
    
    # Discovery
    SYSTEM_INFORMATION_DISCOVERY = "T1082"
    NETWORK_SERVICE_DISCOVERY = "T1046"
    
    # Lateral Movement
    REMOTE_SERVICES = "T1021"
    EXPLOITATION_OF_REMOTE_SERVICES = "T1210"
    
    # Collection
    DATA_FROM_LOCAL_SYSTEM = "T1005"
    SCREEN_CAPTURE = "T1113"
    
    # Command and Control
    STANDARD_APPLICATION_LAYER_PROTOCOL = "T1071"
    WEB_SERVICE = "T1102"
    
    # Exfiltration
    DATA_TRANSFER_SIZE_LIMITS = "T1030"
    EXFILTRATION_OVER_C2_CHANNEL = "T1041"
    
    # Impact
    DATA_MANIPULATION = "T1565"
    SERVICE_STOP = "T1489"

@dataclass
class MITRETechnique:
    """Repräsentiert eine MITRE ATT&CK Technik."""
    technique_id: str
    name: str
    description: str
    tactic: str
    subtechniques: List[str]
    detection_methods: List[str]
    mitigation_methods: List[str]
    examples: List[str]
    severity: str  # low, medium, high, critical

@dataclass
class ThreatIndicator:
    """Repräsentiert einen Bedrohungsindikator."""
    indicator_id: str
    type: str  # IP, domain, hash, behavior
    value: str
    confidence: float  # 0.0 - 1.0
    threat_level: str  # low, medium, high, critical
    first_seen: datetime
    last_seen: datetime
    source: str
    mitre_techniques: List[str]
    tags: List[str]

class MITREAttacker:
    """Hauptklasse für MITRE ATT&CK Integration."""
    
    def __init__(self, config: dict):
        self.config = config
        self.db_path = Path(__file__).parent.parent / 'data' / 'threat_intelligence.db'
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Lade MITRE-Daten
        self.techniques = {}
        self.tactics = {}
        self.subtechniques = {}
        
        # Initialisiere Datenbank
        self._init_database()
        self._load_mitre_data()
        
        # Threat Intelligence Feeds
        self.threat_feeds = self._init_threat_feeds()
        
        print("MITRE ATT&CK Threat Intelligence System initialisiert")
    
    def _init_database(self):
        """Initialisiert die Threat Intelligence Datenbank."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Taktiken-Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tactics (
                tactic_id TEXT PRIMARY KEY,
                name TEXT,
                description TEXT,
                phase TEXT
            )
        ''')
        
        # Techniken-Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS techniques (
                technique_id TEXT PRIMARY KEY,
                name TEXT,
                description TEXT,
                tactic_id TEXT,
                severity TEXT,
                detection_methods TEXT,
                mitigation_methods TEXT,
                examples TEXT,
                FOREIGN KEY (tactic_id) REFERENCES tactics (tactic_id)
            )
        ''')
        
        # Bedrohungsindikatoren-Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS threat_indicators (
                indicator_id TEXT PRIMARY KEY,
                type TEXT,
                value TEXT,
                confidence REAL,
                threat_level TEXT,
                first_seen TEXT,
                last_seen TEXT,
                source TEXT,
                mitre_techniques TEXT,
                tags TEXT
            )
        ''')
        
        # Erkennungen-Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detections (
                detection_id TEXT PRIMARY KEY,
                timestamp TEXT,
                source_ip TEXT,
                technique_id TEXT,
                confidence REAL,
                severity TEXT,
                details TEXT,
                response_taken TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_mitre_data(self):
        """Lädt MITRE ATT&CK Daten."""
        # Lade eingebettete MITRE-Daten
        mitre_data_path = Path(__file__).parent / 'data' / 'mitre_attack.json'
        
        if mitre_data_path.exists():
            with open(mitre_data_path, 'r', encoding='utf-8') as f:
                mitre_data = json.load(f)
                self._parse_mitre_data(mitre_data)
        else:
            # Fallback: Erstelle Basis-MITRE-Daten
            self._create_basic_mitre_data()
    
    def _create_basic_mitre_data(self):
        """Erstellt Basis-MITRE-Daten für den Fall, dass keine externen Daten verfügbar sind."""
        basic_techniques = {
            "T1595.001": {
                "name": "Port Scan",
                "description": "Adversaries may scan ports to determine which services are available",
                "tactic": "TA0043",
                "severity": "medium",
                "detection_methods": ["Network monitoring", "IDS/IPS alerts", "Firewall logs"],
                "mitigation_methods": ["Network segmentation", "Port filtering", "Rate limiting"],
                "examples": ["Nmap scans", "Masscan", "Custom port scanners"]
            },
            "T1110": {
                "name": "Brute Force",
                "description": "Adversaries may use brute force techniques to gain access to accounts",
                "tactic": "TA0006",
                "severity": "high",
                "detection_methods": ["Failed login monitoring", "Account lockout alerts", "Authentication logs"],
                "mitigation_methods": ["Multi-factor authentication", "Account lockout policies", "Strong passwords"],
                "examples": ["Password spraying", "Credential stuffing", "Dictionary attacks"]
            },
            "T1046": {
                "name": "Network Service Discovery",
                "description": "Adversaries may attempt to get a listing of services running on remote hosts",
                "tactic": "TA0007",
                "severity": "medium",
                "detection_methods": ["Network monitoring", "Service enumeration detection", "Log analysis"],
                "mitigation_methods": ["Network segmentation", "Service filtering", "Access controls"],
                "examples": ["Service enumeration tools", "Banner grabbing", "Service identification"]
            }
        }
        
        # Speichere in Datenbank
        self._save_techniques_to_db(basic_techniques)
    
    def _save_techniques_to_db(self, techniques: Dict[str, Any]):
        """Speichert Techniken in der Datenbank."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for tech_id, tech_data in techniques.items():
            cursor.execute('''
                INSERT OR REPLACE INTO techniques 
                (technique_id, name, description, tactic_id, severity, detection_methods, mitigation_methods, examples)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tech_id,
                tech_data['name'],
                tech_data['description'],
                tech_data['tactic'],
                tech_data['severity'],
                json.dumps(tech_data['detection_methods']),
                json.dumps(tech_data['mitigation_methods']),
                json.dumps(tech_data['examples'])
            ))
        
        conn.commit()
        conn.close()
    
    def _init_threat_feeds(self) -> Dict[str, Any]:
        """Initialisiert Threat Intelligence Feeds."""
        return {
            'abuseipdb': {
                'enabled': self.config.get('threat_feeds', {}).get('abuseipdb', {}).get('enabled', False),
                'api_key': self.config.get('threat_feeds', {}).get('abuseipdb', {}).get('api_key', ''),
                'url': 'https://api.abuseipdb.com/api/v2/check'
            },
            'virustotal': {
                'enabled': self.config.get('threat_feeds', {}).get('virustotal', {}).get('enabled', False),
                'api_key': self.config.get('threat_feeds', {}).get('threat_feeds', {}).get('virustotal', {}).get('api_key', ''),
                'url': 'https://www.virustotal.com/vtapi/v2/ip-address/report'
            },
            'alienvault': {
                'enabled': self.config.get('threat_feeds', {}).get('alienvault', {}).get('enabled', False),
                'url': 'https://otx.alienvault.com/api/v1/indicators/IPv4/'
            }
        }
    
    def classify_attack(self, detection_data: Dict[str, Any]) -> Dict[str, Any]:
        """Klassifiziert einen Angriff nach MITRE ATT&CK Framework."""
        try:
            # Extrahiere relevante Features
            features = self._extract_attack_features(detection_data)
            
            # Finde passende MITRE-Techniken
            matched_techniques = self._find_matching_techniques(features)
            
            # Berechne Konfidenz und Schweregrad
            confidence, severity = self._calculate_attack_metrics(features, matched_techniques)
            
            # Erstelle Klassifikation
            classification = {
                'mitre_tactics': [tech.tactic for tech in matched_techniques],
                'mitre_techniques': [tech.technique_id for tech in matched_techniques],
                'confidence': confidence,
                'severity': severity,
                'attack_chain': self._build_attack_chain(matched_techniques),
                'recommendations': self._generate_recommendations(matched_techniques),
                'threat_level': self._determine_threat_level(confidence, severity)
            }
            
            # Speichere Erkennung
            self._save_detection(detection_data, classification)
            
            return classification
            
        except Exception as e:
            print(f"Fehler bei der Angriffsklassifikation: {e}")
            return {
                'mitre_tactics': [],
                'mitre_techniques': [],
                'confidence': 0.0,
                'severity': 'unknown',
                'attack_chain': [],
                'recommendations': [],
                'threat_level': 'unknown'
            }
    
    def _extract_attack_features(self, detection_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extrahiert relevante Features für die MITRE-Klassifikation."""
        features = {
            'attack_type': detection_data.get('type', 'unknown'),
            'source_ip': detection_data.get('source_ip', ''),
            'destination_ip': detection_data.get('destination_ip', ''),
            'ports': detection_data.get('ports', []),
            'protocols': detection_data.get('protocols', []),
            'payload': detection_data.get('payload', ''),
            'behavior': detection_data.get('behavior', []),
            'timing': detection_data.get('timing', {}),
            'volume': detection_data.get('volume', 0),
            'patterns': detection_data.get('patterns', [])
        }
        
        return features
    
    def _find_matching_techniques(self, features: Dict[str, Any]) -> List[MITRETechnique]:
        """Findet passende MITRE-Techniken basierend auf Features."""
        matched_techniques = []
        
        # Lade alle verfügbaren Techniken aus der Datenbank
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM techniques')
        techniques = cursor.fetchall()
        conn.close()
        
        for tech_data in techniques:
            technique = self._create_technique_from_db(tech_data)
            if self._technique_matches_features(technique, features):
                matched_techniques.append(technique)
        
        return matched_techniques
    
    def _create_technique_from_db(self, tech_data: tuple) -> MITRETechnique:
        """Erstellt ein MITRETechnique-Objekt aus Datenbankdaten."""
        return MITRETechnique(
            technique_id=tech_data[0],
            name=tech_data[1],
            description=tech_data[2],
            tactic=tech_data[3],
            severity=tech_data[4],
            detection_methods=json.loads(tech_data[5]) if tech_data[5] else [],
            mitigation_methods=json.loads(tech_data[6]) if tech_data[6] else [],
            examples=json.loads(tech_data[7]) if tech_data[7] else [],
            subtechniques=[]
        )
    
    def _technique_matches_features(self, technique: MITRETechnique, features: Dict[str, Any]) -> bool:
        """Überprüft, ob eine Technik zu den Features passt."""
        # Einfache Heuristik für Technik-Matching
        if technique.technique_id == "T1595.001":  # Port Scan
            return (len(features['ports']) > 5 or 
                   features['volume'] > 100 or 
                   'port_scan' in features['attack_type'].lower())
        
        elif technique.technique_id == "T1110":  # Brute Force
            return ('brute' in features['attack_type'].lower() or
                   'auth' in features['attack_type'].lower() or
                   features['volume'] > 50)
        
        elif technique.technique_id == "T1046":  # Network Service Discovery
            return (len(features['protocols']) > 3 or
                   'discovery' in features['attack_type'].lower())
        
        return False
    
    def _calculate_attack_metrics(self, features: Dict[str, Any], techniques: List[MITRETechnique]) -> Tuple[float, str]:
        """Berechnet Konfidenz und Schweregrad des Angriffs."""
        if not techniques:
            return 0.0, 'unknown'
        
        # Berechne Konfidenz basierend auf Feature-Matches
        confidence = 0.0
        severity_scores = []
        
        for technique in techniques:
            # Basis-Konfidenz
            tech_confidence = 0.5
            
            # Erhöhe Konfidenz basierend auf Feature-Matches
            if technique.technique_id == "T1595.001" and len(features['ports']) > 10:
                tech_confidence += 0.3
            elif technique.technique_id == "T1110" and features['volume'] > 100:
                tech_confidence += 0.4
            
            confidence = max(confidence, tech_confidence)
            severity_scores.append(self._severity_to_score(technique.severity))
        
        # Normalisiere Konfidenz
        confidence = min(1.0, confidence)
        
        # Bestimme Gesamt-Schweregrad
        if severity_scores:
            avg_severity_score = sum(severity_scores) / len(severity_scores)
            severity = self._score_to_severity(avg_severity_score)
        else:
            severity = 'medium'
        
        return confidence, severity
    
    def _severity_to_score(self, severity: str) -> int:
        """Konvertiert Schweregrad zu numerischem Score."""
        severity_map = {
            'low': 1,
            'medium': 2,
            'high': 3,
            'critical': 4
        }
        return severity_map.get(severity.lower(), 2)
    
    def _score_to_severity(self, score: float) -> str:
        """Konvertiert numerischen Score zu Schweregrad."""
        if score >= 3.5:
            return 'critical'
        elif score >= 2.5:
            return 'high'
        elif score >= 1.5:
            return 'medium'
        else:
            return 'low'
    
    def _build_attack_chain(self, techniques: List[MITRETechnique]) -> List[Dict[str, Any]]:
        """Baut eine Angriffskette aus den erkannten Techniken."""
        attack_chain = []
        
        for technique in techniques:
            chain_step = {
                'phase': technique.tactic,
                'technique': technique.technique_id,
                'name': technique.name,
                'description': technique.description,
                'severity': technique.severity
            }
            attack_chain.append(chain_step)
        
        # Sortiere nach MITRE-Phase
        phase_order = {
            'TA0043': 1,  # Reconnaissance
            'TA0042': 2,  # Resource Development
            'TA0001': 3,  # Initial Access
            'TA0002': 4,  # Execution
            'TA0003': 5,  # Persistence
            'TA0004': 6,  # Privilege Escalation
            'TA0005': 7,  # Defense Evasion
            'TA0006': 8,  # Credential Access
            'TA0007': 9,  # Discovery
            'TA0008': 10, # Lateral Movement
            'TA0009': 11, # Collection
            'TA0011': 12, # Command and Control
            'TA0010': 13, # Exfiltration
            'TA0040': 14  # Impact
        }
        
        attack_chain.sort(key=lambda x: phase_order.get(x['phase'], 999))
        return attack_chain
    
    def _generate_recommendations(self, techniques: List[MITRETechnique]) -> List[str]:
        """Generiert Empfehlungen basierend auf den erkannten Techniken."""
        recommendations = []
        
        for technique in techniques:
            for mitigation in technique.mitigation_methods:
                if mitigation not in recommendations:
                    recommendations.append(mitigation)
        
        return recommendations[:5]  # Maximal 5 Empfehlungen
    
    def _determine_threat_level(self, confidence: float, severity: str) -> str:
        """Bestimmt das Gesamt-Bedrohungsniveau."""
        if confidence >= 0.8 and severity in ['high', 'critical']:
            return 'critical'
        elif confidence >= 0.6 and severity in ['medium', 'high']:
            return 'high'
        elif confidence >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _save_detection(self, detection_data: Dict[str, Any], classification: Dict[str, Any]):
        """Speichert eine Erkennung in der Datenbank."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            detection_id = hashlib.md5(
                f"{detection_data.get('source_ip', '')}{datetime.now().isoformat()}".encode()
            ).hexdigest()
            
            cursor.execute('''
                INSERT INTO detections 
                (detection_id, timestamp, source_ip, technique_id, confidence, severity, details, response_taken)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                detection_id,
                datetime.now().isoformat(),
                detection_data.get('source_ip', ''),
                ','.join(classification.get('mitre_techniques', [])),
                classification.get('confidence', 0.0),
                classification.get('severity', 'unknown'),
                json.dumps(detection_data),
                'pending'  # Response wird später gesetzt
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Fehler beim Speichern der Erkennung: {e}")
    
    def get_threat_intelligence(self, indicator: str, indicator_type: str = 'ip') -> Optional[ThreatIndicator]:
        """Holt Threat Intelligence für einen Indikator."""
        try:
            # Prüfe lokale Datenbank
            local_intel = self._get_local_intelligence(indicator, indicator_type)
            if local_intel:
                return local_intel
            
            # Prüfe externe Feeds
            external_intel = self._query_external_feeds(indicator, indicator_type)
            if external_intel:
                self._save_intelligence(external_intel)
                return external_intel
            
            return None
            
        except Exception as e:
            print(f"Fehler beim Abrufen von Threat Intelligence: {e}")
            return None
    
    def _get_local_intelligence(self, indicator: str, indicator_type: str) -> Optional[ThreatIndicator]:
        """Holt lokale Threat Intelligence."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM threat_indicators 
            WHERE value = ? AND type = ?
        ''', (indicator, indicator_type))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return ThreatIndicator(
                indicator_id=result[0],
                type=result[1],
                value=result[2],
                confidence=result[3],
                threat_level=result[4],
                first_seen=datetime.fromisoformat(result[5]),
                last_seen=datetime.fromisoformat(result[6]),
                source=result[7],
                mitre_techniques=json.loads(result[8]) if result[8] else [],
                tags=json.loads(result[9]) if result[9] else []
            )
        
        return None
    
    def _query_external_feeds(self, indicator: str, indicator_type: str) -> Optional[ThreatIndicator]:
        """Fragt externe Threat Intelligence Feeds ab."""
        if indicator_type == 'ip':
            return self._query_ip_feeds(indicator)
        elif indicator_type == 'domain':
            return self._query_domain_feeds(indicator)
        elif indicator_type == 'hash':
            return self._query_hash_feeds(indicator)
        
        return None
    
    def _query_ip_feeds(self, ip: str) -> Optional[ThreatIndicator]:
        """Fragt IP-basierte Threat Feeds ab."""
        # AbuseIPDB
        if self.threat_feeds['abuseipdb']['enabled']:
            abuse_score = self._query_abuseipdb(ip)
            if abuse_score > 50:  # Hoher Missbrauch-Score
                return ThreatIndicator(
                    indicator_id=hashlib.md5(ip.encode()).hexdigest(),
                    type='ip',
                    value=ip,
                    confidence=abuse_score / 100.0,
                    threat_level='high' if abuse_score > 80 else 'medium',
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    source='AbuseIPDB',
                    mitre_techniques=[],
                    tags=['malicious', 'abuse']
                )
        
        return None
    
    def _query_abuseipdb(self, ip: str) -> int:
        """Fragt AbuseIPDB für eine IP ab."""
        try:
            if not self.threat_feeds['abuseipdb']['api_key']:
                return 0
            
            headers = {
                'Accept': 'application/json',
                'Key': self.threat_feeds['abuseipdb']['api_key']
            }
            
            params = {
                'ipAddress': ip,
                'maxAgeInDays': '90'
            }
            
            response = requests.get(
                self.threat_feeds['abuseipdb']['url'],
                headers=headers,
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', {}).get('abuseConfidenceScore', 0)
            
            return 0
            
        except Exception as e:
            print(f"Fehler bei AbuseIPDB-Abfrage: {e}")
            return 0
    
    def _save_intelligence(self, intelligence: ThreatIndicator):
        """Speichert Threat Intelligence in der lokalen Datenbank."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO threat_indicators 
                (indicator_id, type, value, confidence, threat_level, first_seen, last_seen, source, mitre_techniques, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                intelligence.indicator_id,
                intelligence.type,
                intelligence.value,
                intelligence.confidence,
                intelligence.threat_level,
                intelligence.first_seen.isoformat(),
                intelligence.last_seen.isoformat(),
                intelligence.source,
                json.dumps(intelligence.mitre_techniques),
                json.dumps(intelligence.tags)
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Fehler beim Speichern der Threat Intelligence: {e}")
    
    def get_attack_statistics(self, timeframe_days: int = 30) -> Dict[str, Any]:
        """Gibt Angriffsstatistiken für einen Zeitraum zurück."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            since_date = (datetime.now() - timedelta(days=timeframe_days)).isoformat()
            
            # Gesamtanzahl Erkennungen
            cursor.execute('''
                SELECT COUNT(*) FROM detections 
                WHERE timestamp > ?
            ''', (since_date,))
            total_detections = cursor.fetchone()[0]
            
            # Erkennungen nach Schweregrad
            cursor.execute('''
                SELECT severity, COUNT(*) FROM detections 
                WHERE timestamp > ?
                GROUP BY severity
            ''', (since_date,))
            severity_counts = dict(cursor.fetchall())
            
            # Top-Techniken
            cursor.execute('''
                SELECT technique_id, COUNT(*) FROM detections 
                WHERE timestamp > ?
                GROUP BY technique_id
                ORDER BY COUNT(*) DESC
                LIMIT 10
            ''', (since_date,))
            top_techniques = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                'total_detections': total_detections,
                'severity_distribution': severity_counts,
                'top_techniques': top_techniques,
                'timeframe_days': timeframe_days,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Fehler beim Abrufen der Statistiken: {e}")
            return {}
    
    def export_mitre_matrix(self, output_path: str = None) -> str:
        """Exportiert die MITRE ATT&CK Matrix."""
        if not output_path:
            output_path = Path(__file__).parent.parent / 'exports' / 'mitre_matrix.json'
        
        output_path.parent.mkdir(exist_ok=True)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Hole alle Taktiken und Techniken
            cursor.execute('''
                SELECT t.tactic_id, t.name as tactic_name, 
                       tech.technique_id, tech.name as technique_name, tech.severity
                FROM tactics t
                LEFT JOIN techniques tech ON t.tactic_id = tech.tactic_id
                ORDER BY t.tactic_id, tech.technique_id
            ''')
            
            results = cursor.fetchall()
            conn.close()
            
            # Strukturiere Matrix
            matrix = {}
            for row in results:
                tactic_id, tactic_name, tech_id, tech_name, severity = row
                
                if tactic_id not in matrix:
                    matrix[tactic_id] = {
                        'name': tactic_name,
                        'techniques': {}
                    }
                
                if tech_id:
                    matrix[tactic_id]['techniques'][tech_id] = {
                        'name': tech_name,
                        'severity': severity
                    }
            
            # Speichere Matrix
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(matrix, f, indent=2, ensure_ascii=False)
            
            print(f"✅ MITRE Matrix exportiert nach: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"Fehler beim Exportieren der MITRE Matrix: {e}")
            return ""

class ThreatIntelligenceManager:
    """Verwaltet das Threat Intelligence System."""
    
    def __init__(self, config: dict):
        self.config = config
        self.mitre_attacker = MITREAttacker(config)
        
    def analyze_detection(self, detection_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analysiert eine Erkennung mit dem Threat Intelligence System."""
        return self.mitre_attacker.classify_attack(detection_data)
    
    def get_intelligence(self, indicator: str, indicator_type: str = 'ip') -> Optional[ThreatIndicator]:
        """Holt Threat Intelligence für einen Indikator."""
        return self.mitre_attacker.get_threat_intelligence(indicator, indicator_type)
    
    def get_statistics(self, timeframe_days: int = 30) -> Dict[str, Any]:
        """Gibt Angriffsstatistiken zurück."""
        return self.mitre_attacker.get_attack_statistics(timeframe_days)
    
    def export_matrix(self, output_path: str = None) -> str:
        """Exportiert die MITRE ATT&CK Matrix."""
        return self.mitre_attacker.export_mitre_matrix(output_path)
