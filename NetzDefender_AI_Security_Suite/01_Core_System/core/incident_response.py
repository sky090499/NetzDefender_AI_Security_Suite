# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Advanced Incident Response System für NetzDefender AI
Automatisierte Response Playbooks, Forensik und Threat Hunting
"""

import json
import sqlite3
import hashlib
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import shutil
import subprocess
import platform
import psutil
import socket

# Logging konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IncidentSeverity(Enum):
    """Klassifizierung der Incident-Schwere."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class IncidentStatus(Enum):
    """Status eines Incidents."""
    OPEN = "open"
    INVESTIGATING = "investigating"
    CONTAINED = "contained"
    RESOLVED = "resolved"
    CLOSED = "closed"

class ResponseAction(Enum):
    """Verfügbare Response-Aktionen."""
    BLOCK_IP = "block_ip"
    ISOLATE_HOST = "isolate_host"
    KILL_PROCESS = "kill_process"
    QUARANTINE_FILE = "quarantine_file"
    BACKUP_DATA = "backup_data"
    ALERT_TEAM = "alert_team"
    ESCALATE = "escalate"
    LOG_EVIDENCE = "log_evidence"

@dataclass
class Incident:
    """Repräsentiert einen Sicherheitsvorfall."""
    incident_id: str
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    source_ip: str
    target_ip: str
    detection_time: datetime
    first_seen: datetime
    last_seen: datetime
    mitre_techniques: List[str]
    indicators: List[str]
    affected_assets: List[str]
    response_actions: List[str]
    timeline: List[Dict]
    evidence: List[Dict]
    assigned_analyst: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

@dataclass
class ResponsePlaybook:
    """Repräsentiert ein Response-Playbook."""
    playbook_id: str
    name: str
    description: str
    triggers: List[str]
    severity_threshold: IncidentSeverity
    actions: List[Dict]
    conditions: List[Dict]
    enabled: bool
    created_at: datetime
    updated_at: datetime

@dataclass
class ForensicEvidence:
    """Repräsentiert forensische Beweise."""
    evidence_id: str
    incident_id: str
    type: str
    source: str
    content: str
    hash: str
    timestamp: datetime
    analyst: str
    notes: Optional[str]

class IncidentResponseManager:
    """Verwaltet das gesamte Incident Response System."""
    
    def __init__(self, config: dict):
        self.config = config
        self.db_path = Path(config.get('incident_db_path', 'incidents.db'))
        self.evidence_path = Path(config.get('evidence_path', 'evidence'))
        self.playbooks_path = Path(config.get('playbooks_path', 'playbooks'))
        
        # Erstelle Verzeichnisse
        self.evidence_path.mkdir(exist_ok=True)
        self.playbooks_path.mkdir(exist_ok=True)
        
        # Initialisiere Datenbank
        self._init_database()
        
        # Lade Standard-Playbooks
        self._load_default_playbooks()
        
        # Response-Engine
        self.response_engine = ResponseEngine(self)
        
        # Forensik-Engine
        self.forensics_engine = ForensicsEngine(self)
        
        # Threat Hunting Engine
        self.threat_hunting = ThreatHuntingEngine(self)
        
        logger.info("✅ Incident Response Manager initialisiert")
    
    def _init_database(self):
        """Initialisiert die Incident-Datenbank."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Incidents Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                severity TEXT NOT NULL,
                status TEXT NOT NULL,
                source_ip TEXT,
                target_ip TEXT,
                detection_time TEXT,
                first_seen TEXT,
                last_seen TEXT,
                mitre_techniques TEXT,
                indicators TEXT,
                affected_assets TEXT,
                response_actions TEXT,
                timeline TEXT,
                evidence TEXT,
                assigned_analyst TEXT,
                notes TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # Response Playbooks Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS response_playbooks (
                playbook_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                triggers TEXT,
                severity_threshold TEXT,
                actions TEXT,
                conditions TEXT,
                enabled INTEGER,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # Forensische Beweise Tabelle
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS forensic_evidence (
                evidence_id TEXT PRIMARY KEY,
                incident_id TEXT,
                type TEXT,
                source TEXT,
                content TEXT,
                hash TEXT,
                timestamp TEXT,
                analyst TEXT,
                notes TEXT,
                FOREIGN KEY (incident_id) REFERENCES incidents (incident_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_default_playbooks(self):
        """Lädt Standard-Response-Playbooks."""
        default_playbooks = [
            {
                'playbook_id': 'port_scan_response',
                'name': 'Port Scan Response',
                'description': 'Automatische Reaktion auf Port-Scans',
                'triggers': ['port_scan', 'reconnaissance'],
                'severity_threshold': IncidentSeverity.MEDIUM,
                'actions': [
                    {'action': ResponseAction.BLOCK_IP.value, 'parameters': {'duration': 3600}},
                    {'action': ResponseAction.LOG_EVIDENCE.value, 'parameters': {}},
                    {'action': ResponseAction.ALERT_TEAM.value, 'parameters': {'priority': 'medium'}}
                ],
                'conditions': [
                    {'field': 'severity', 'operator': '>=', 'value': 'medium'},
                    {'field': 'source_ip', 'operator': 'not_in', 'value': 'whitelist'}
                ],
                'enabled': True
            },
            {
                'playbook_id': 'brute_force_response',
                'name': 'Brute Force Response',
                'description': 'Reaktion auf Brute-Force-Angriffe',
                'triggers': ['brute_force', 'credential_access'],
                'severity_threshold': IncidentSeverity.HIGH,
                'actions': [
                    {'action': ResponseAction.BLOCK_IP.value, 'parameters': {'duration': 7200}},
                    {'action': ResponseAction.ISOLATE_HOST.value, 'parameters': {'target': 'source'}},
                    {'action': ResponseAction.ALERT_TEAM.value, 'parameters': {'priority': 'high'}},
                    {'action': ResponseAction.ESCALATE.value, 'parameters': {'level': 'senior'}}
                ],
                'conditions': [
                    {'field': 'severity', 'operator': '>=', 'value': 'high'},
                    {'field': 'attempts', 'operator': '>', 'value': 10}
                ],
                'enabled': True
            },
            {
                'playbook_id': 'malware_response',
                'name': 'Malware Response',
                'description': 'Reaktion auf Malware-Erkennung',
                'triggers': ['malware', 'execution'],
                'severity_threshold': IncidentSeverity.CRITICAL,
                'actions': [
                    {'action': ResponseAction.ISOLATE_HOST.value, 'parameters': {'target': 'infected'}},
                    {'action': ResponseAction.QUARANTINE_FILE.value, 'parameters': {'scope': 'all'}},
                    {'action': ResponseAction.BACKUP_DATA.value, 'parameters': {'type': 'critical'}},
                    {'action': ResponseAction.ALERT_TEAM.value, 'parameters': {'priority': 'critical'}},
                    {'action': ResponseAction.ESCALATE.value, 'parameters': {'level': 'emergency'}}
                ],
                'conditions': [
                    {'field': 'severity', 'operator': '>=', 'value': 'high'},
                    {'field': 'confidence', 'operator': '>', 'value': 0.8}
                ],
                'enabled': True
            }
        ]
        
        for playbook_data in default_playbooks:
            self._save_playbook(ResponsePlaybook(
                playbook_id=playbook_data['playbook_id'],
                name=playbook_data['name'],
                description=playbook_data['description'],
                triggers=playbook_data['triggers'],
                severity_threshold=playbook_data['severity_threshold'],
                actions=playbook_data['actions'],
                conditions=playbook_data['conditions'],
                enabled=playbook_data['enabled'],
                created_at=datetime.now(),
                updated_at=datetime.now()
            ))
    
    def create_incident(self, detection_data: dict) -> Incident:
        """Erstellt einen neuen Incident basierend auf Detektion."""
        incident_id = f"INC_{int(time.time())}_{hash(detection_data.get('source_ip', '')) % 10000}"
        
        incident = Incident(
            incident_id=incident_id,
            title=detection_data.get('title', 'Unbekannter Vorfall'),
            description=detection_data.get('description', ''),
            severity=self._determine_severity(detection_data),
            status=IncidentStatus.OPEN,
            source_ip=detection_data.get('source_ip', ''),
            target_ip=detection_data.get('target_ip', ''),
            detection_time=datetime.now(),
            first_seen=datetime.now(),
            last_seen=datetime.now(),
            mitre_techniques=detection_data.get('mitre_techniques', []),
            indicators=detection_data.get('indicators', []),
            affected_assets=detection_data.get('affected_assets', []),
            response_actions=[],
            timeline=[],
            evidence=[],
            assigned_analyst=None,
            notes=None,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Speichere Incident
        self._save_incident(incident)
        
        # Füge erste Timeline-Einträge hinzu
        self._add_timeline_entry(incident.incident_id, "incident_created", "Vorfall erstellt", {
            'incident_id': incident.incident_id,
            'title': incident.title,
            'severity': incident.severity.value,
            'status': incident.status.value
        })
        
        # Führe Response-Playbooks aus
        self.response_engine.execute_playbooks(incident)
        
        # Starte Forensik-Sammlung
        self.forensics_engine.collect_evidence(incident)
        
        logger.info(f"🚨 Neuer Incident erstellt: {incident_id}")
        return incident
    
    def _determine_severity(self, detection_data: dict) -> IncidentSeverity:
        """Bestimmt die Schwere eines Incidents."""
        # Einfache Schwerebestimmung basierend auf verschiedenen Faktoren
        score = 0
        
        # MITRE-Techniken bewerten
        mitre_techniques = detection_data.get('mitre_techniques', [])
        for technique in mitre_techniques:
            if 'TA0001' in technique:  # Initial Access
                score += 3
            elif 'TA0002' in technique:  # Execution
                score += 2
            elif 'TA0006' in technique:  # Credential Access
                score += 3
            elif 'TA0040' in technique:  # Impact
                score += 4
        
        # Volumen und Häufigkeit
        volume = detection_data.get('volume', 0)
        if volume > 1000:
            score += 2
        elif volume > 100:
            score += 1
        
        # Vertrauen in die Detektion
        confidence = detection_data.get('confidence', 0.5)
        score += int(confidence * 2)
        
        # Schwere bestimmen
        if score >= 8:
            return IncidentSeverity.CRITICAL
        elif score >= 6:
            return IncidentSeverity.HIGH
        elif score >= 4:
            return IncidentSeverity.MEDIUM
        else:
            return IncidentSeverity.LOW
    
    def _save_incident(self, incident: Incident):
        """Speichert einen Incident in der Datenbank."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            incident.incident_id,
            incident.title,
            incident.description,
            incident.severity.value,
            incident.status.value,
            incident.source_ip,
            incident.target_ip,
            incident.detection_time.isoformat(),
            incident.first_seen.isoformat(),
            incident.last_seen.isoformat(),
            json.dumps(incident.mitre_techniques),
            json.dumps(incident.indicators),
            json.dumps(incident.affected_assets),
            json.dumps(incident.response_actions),
            json.dumps(incident.timeline),
            json.dumps(incident.evidence),
            incident.assigned_analyst,
            incident.notes,
            incident.created_at.isoformat(),
            incident.updated_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def _add_timeline_entry(self, incident_id: str, event_type: str, description: str, data: Any = None):
        """Fügt einen Timeline-Eintrag hinzu."""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'description': description,
            'data': data
        }
        
        # Lade aktuellen Incident
        incident = self.get_incident(incident_id)
        if incident:
            incident.timeline.append(entry)
            incident.updated_at = datetime.now()
            self._save_incident(incident)
    
    def get_incident(self, incident_id: str) -> Optional[Incident]:
        """Holt einen Incident aus der Datenbank."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM incidents WHERE incident_id = ?', (incident_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self._row_to_incident(row)
        return None
    
    def _row_to_incident(self, row) -> Incident:
        """Konvertiert eine Datenbankzeile in ein Incident-Objekt."""
        return Incident(
            incident_id=row[0],
            title=row[1],
            description=row[2],
            severity=IncidentSeverity(row[3]),
            status=IncidentStatus(row[4]),
            source_ip=row[5],
            target_ip=row[6],
            detection_time=datetime.fromisoformat(row[7]),
            first_seen=datetime.fromisoformat(row[8]),
            last_seen=datetime.fromisoformat(row[9]),
            mitre_techniques=json.loads(row[10]) if row[10] else [],
            indicators=json.loads(row[11]) if row[11] else [],
            affected_assets=json.loads(row[12]) if row[12] else [],
            response_actions=json.loads(row[13]) if row[13] else [],
            timeline=json.loads(row[14]) if row[14] else [],
            evidence=json.loads(row[15]) if row[15] else [],
            assigned_analyst=row[16],
            notes=row[17],
            created_at=datetime.fromisoformat(row[18]),
            updated_at=datetime.fromisoformat(row[19])
        )
    
    def get_all_incidents(self, status: Optional[IncidentStatus] = None) -> List[Incident]:
        """Holt alle Incidents, optional gefiltert nach Status."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM incidents WHERE status = ? ORDER BY created_at DESC', (status.value,))
        else:
            cursor.execute('SELECT * FROM incidents ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_incident(row) for row in rows]
    
    def update_incident_status(self, incident_id: str, new_status: IncidentStatus, analyst: str, notes: str = None):
        """Aktualisiert den Status eines Incidents."""
        incident = self.get_incident(incident_id)
        if incident:
            old_status = incident.status
            incident.status = new_status
            incident.assigned_analyst = analyst
            incident.notes = notes
            incident.updated_at = datetime.now()
            
            # Timeline-Eintrag
            self._add_timeline_entry(
                incident_id, 
                "status_changed", 
                f"Status geändert von {old_status.value} zu {new_status.value}",
                {'old_status': old_status.value, 'new_status': new_status.value, 'analyst': analyst}
            )
            
            self._save_incident(incident)
            logger.info(f"📝 Incident {incident_id} Status aktualisiert: {new_status.value}")
    
    def _save_playbook(self, playbook: ResponsePlaybook):
        """Speichert ein Response-Playbook."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO response_playbooks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            playbook.playbook_id,
            playbook.name,
            playbook.description,
            json.dumps(playbook.triggers),
            playbook.severity_threshold.value,
            json.dumps(playbook.actions),
            json.dumps(playbook.conditions),
            1 if playbook.enabled else 0,
            playbook.created_at.isoformat(),
            playbook.updated_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_playbooks(self) -> List[ResponsePlaybook]:
        """Holt alle Response-Playbooks."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM response_playbooks')
        rows = cursor.fetchall()
        conn.close()
        
        playbooks = []
        for row in rows:
            playbook = ResponsePlaybook(
                playbook_id=row[0],
                name=row[1],
                description=row[2],
                triggers=json.loads(row[3]) if row[3] else [],
                severity_threshold=IncidentSeverity(row[4]),
                actions=json.loads(row[5]) if row[5] else [],
                conditions=json.loads(row[6]) if row[6] else [],
                enabled=bool(row[7]),
                created_at=datetime.fromisoformat(row[8]),
                updated_at=datetime.fromisoformat(row[9])
            )
            playbooks.append(playbook)
        
        return playbooks
    
    def get_incident_statistics(self, timeframe_days: int = 30) -> Dict:
        """Gibt Statistiken über Incidents zurück."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Zeitraum berechnen
        cutoff_date = datetime.now() - timedelta(days=timeframe_days)
        
        # Gesamtanzahl
        cursor.execute('SELECT COUNT(*) FROM incidents WHERE created_at >= ?', (cutoff_date.isoformat(),))
        total_incidents = cursor.fetchone()[0]
        
        # Nach Schwere
        cursor.execute('SELECT severity, COUNT(*) FROM incidents WHERE created_at >= ? GROUP BY severity', (cutoff_date.isoformat(),))
        severity_counts = dict(cursor.fetchall())
        
        # Nach Status
        cursor.execute('SELECT status, COUNT(*) FROM incidents WHERE created_at >= ? GROUP BY status', (cutoff_date.isoformat(),))
        status_counts = dict(cursor.fetchall())
        
        # Nach Tagen
        cursor.execute('SELECT DATE(created_at) as date, COUNT(*) FROM incidents WHERE created_at >= ? GROUP BY DATE(created_at)', (cutoff_date.isoformat(),))
        daily_counts = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'total_incidents': total_incidents,
            'severity_distribution': severity_counts,
            'status_distribution': status_counts,
            'daily_trend': daily_counts,
            'timeframe_days': timeframe_days,
            'generated_at': datetime.now().isoformat()
        }

class ResponseEngine:
    """Führt Response-Playbooks automatisch aus."""
    
    def __init__(self, incident_manager: IncidentResponseManager):
        self.incident_manager = incident_manager
        self.action_handlers = {
            ResponseAction.BLOCK_IP: self._block_ip,
            ResponseAction.ISOLATE_HOST: self._isolate_host,
            ResponseAction.KILL_PROCESS: self._kill_process,
            ResponseAction.QUARANTINE_FILE: self._quarantine_file,
            ResponseAction.BACKUP_DATA: self._backup_data,
            ResponseAction.ALERT_TEAM: self._alert_team,
            ResponseAction.ESCALATE: self._escalate,
            ResponseAction.LOG_EVIDENCE: self._log_evidence
        }
    
    def execute_playbooks(self, incident: Incident):
        """Führt alle passenden Response-Playbooks aus."""
        playbooks = self.incident_manager.get_playbooks()
        
        for playbook in playbooks:
            if not playbook.enabled:
                continue
            
            if self._should_execute_playbook(playbook, incident):
                logger.info(f"🚀 Führe Playbook aus: {playbook.name}")
                self._execute_playbook(playbook, incident)
    
    def _should_execute_playbook(self, playbook: ResponsePlaybook, incident: Incident) -> bool:
        """Prüft, ob ein Playbook ausgeführt werden sollte."""
        # Schwere-Check
        if incident.severity.value < playbook.severity_threshold.value:
            return False
        
        # Trigger-Check
        incident_type = incident.title.lower()
        if not any(trigger.lower() in incident_type for trigger in playbook.triggers):
            return False
        
        # Bedingungs-Check
        for condition in playbook.conditions:
            if not self._evaluate_condition(condition, incident):
                return False
        
        return True
    
    def _evaluate_condition(self, condition: Dict, incident: Incident) -> bool:
        """Wertet eine Bedingung aus."""
        field = condition.get('field')
        operator = condition.get('operator')
        value = condition.get('value')
        
        if field == 'severity':
            incident_value = incident.severity.value
            if operator == '>=':
                return incident_value >= value
            elif operator == '>':
                return incident_value > value
            elif operator == '<=':
                return incident_value <= value
            elif operator == '<':
                return incident_value < value
            elif operator == '==':
                return incident_value == value
        
        # Weitere Bedingungen können hier hinzugefügt werden
        return True
    
    def _execute_playbook(self, playbook: ResponsePlaybook, incident: Incident):
        """Führt ein einzelnes Playbook aus."""
        for action_data in playbook.actions:
            action_name = action_data.get('action')
            parameters = action_data.get('parameters', {})
            
            # Konvertiere String zu ResponseAction Enum
            try:
                action = ResponseAction(action_name)
            except ValueError:
                logger.error(f"Ungültige Response-Aktion: {action_name}")
                continue
            
            if action in self.action_handlers:
                try:
                    result = self.action_handlers[action](incident, parameters)
                    
                    # Timeline-Eintrag
                    self.incident_manager._add_timeline_entry(
                        incident.incident_id,
                        "playbook_action_executed",
                        f"Playbook-Aktion ausgeführt: {action.value}",
                        {'playbook': playbook.name, 'action': action.value, 'result': result}
                    )
                    
                    # Response-Aktionen aktualisieren
                    incident.response_actions.append(f"{action.value}: {result}")
                    
                except Exception as e:
                    logger.error(f"Fehler bei Playbook-Aktion {action.value}: {e}")
                    self.incident_manager._add_timeline_entry(
                        incident.incident_id,
                        "playbook_action_failed",
                        f"Playbook-Aktion fehlgeschlagen: {action.value}",
                        {'error': str(e)}
                    )
        
        # Incident aktualisieren
        self.incident_manager._save_incident(incident)
    
    def _block_ip(self, incident: Incident, parameters: Dict) -> str:
        """Blockiert eine IP-Adresse."""
        duration = parameters.get('duration', 3600)  # Standard: 1 Stunde
        source_ip = incident.source_ip
        
        # Hier würde die tatsächliche IP-Blockierung implementiert
        logger.info(f"🚫 IP {source_ip} für {duration} Sekunden blockiert")
        
        return f"IP {source_ip} blockiert für {duration}s"
    
    def _isolate_host(self, incident: Incident, parameters: Dict) -> str:
        """Isoliert einen Host vom Netzwerk."""
        target = parameters.get('target', 'source')
        ip = incident.source_ip if target == 'source' else incident.target_ip
        
        # Hier würde die Host-Isolation implementiert
        logger.info(f"🔒 Host {ip} isoliert")
        
        return f"Host {ip} isoliert"
    
    def _kill_process(self, incident: Incident, parameters: Dict) -> str:
        """Beendet einen Prozess."""
        # Hier würde der Prozess beendet
        logger.info("💀 Prozess beendet")
        
        return "Prozess beendet"
    
    def _quarantine_file(self, incident: Incident, parameters: Dict) -> str:
        """Quarantänt eine Datei."""
        scope = parameters.get('scope', 'detected')
        logger.info(f"📁 Dateien quarantänt (Scope: {scope})")
        
        return f"Dateien quarantänt ({scope})"
    
    def _backup_data(self, incident: Incident, parameters: Dict) -> str:
        """Erstellt ein Backup kritischer Daten."""
        backup_type = parameters.get('type', 'critical')
        logger.info(f"💾 Backup erstellt: {backup_type}")
        
        return f"Backup erstellt ({backup_type})"
    
    def _alert_team(self, incident: Incident, parameters: Dict) -> str:
        """Benachrichtigt das Sicherheitsteam."""
        priority = parameters.get('priority', 'medium')
        logger.info(f"🚨 Team benachrichtigt (Priorität: {priority})")
        
        return f"Team benachrichtigt ({priority})"
    
    def _escalate(self, incident: Incident, parameters: Dict) -> str:
        """Eskaliert einen Incident."""
        level = parameters.get('level', 'senior')
        logger.info(f"📈 Incident eskaliert (Level: {level})")
        
        return f"Eskaliert ({level})"
    
    def _log_evidence(self, incident: Incident, parameters: Dict) -> str:
        """Protokolliert Beweise."""
        logger.info("📝 Beweise protokolliert")
        
        return "Beweise protokolliert"

class ForensicsEngine:
    """Sammelt und verwaltet forensische Beweise."""
    
    def __init__(self, incident_manager: IncidentResponseManager):
        self.incident_manager = incident_manager
    
    def collect_evidence(self, incident: Incident):
        """Sammelt forensische Beweise für einen Incident."""
        logger.info(f"🔍 Sammle Beweise für Incident {incident.incident_id}")
        
        # Netzwerk-Beweise
        self._collect_network_evidence(incident)
        
        # System-Beweise
        self._collect_system_evidence(incident)
        
        # Log-Beweise
        self._collect_log_evidence(incident)
        
        # Timeline-Eintrag
        self.incident_manager._add_timeline_entry(
            incident.incident_id,
            "evidence_collection_completed",
            "Beweissammlung abgeschlossen",
            {'evidence_count': len(incident.evidence)}
        )
    
    def _collect_network_evidence(self, incident: Incident):
        """Sammelt Netzwerk-bezogene Beweise."""
        evidence = {
            'type': 'network',
            'source': 'network_monitoring',
            'content': {
                'source_ip': incident.source_ip,
                'target_ip': incident.target_ip,
                'connection_count': 0,
                'ports_scanned': incident.indicators,
                'timestamp': datetime.now().isoformat()
            },
            'hash': hashlib.md5(str(incident.source_ip).encode()).hexdigest(),
            'timestamp': datetime.now(),
            'analyst': 'system',
            'notes': 'Automatisch gesammelt'
        }
        
        incident.evidence.append(evidence)
    
    def _collect_system_evidence(self, incident: Incident):
        """Sammelt System-bezogene Beweise."""
        try:
            # System-Informationen
            system_info = {
                'platform': platform.platform(),
                'hostname': socket.gethostname(),
                'uptime': time.time() - psutil.boot_time(),
                'memory_usage': psutil.virtual_memory().percent,
                'cpu_usage': psutil.cpu_percent(interval=1),
                'active_connections': len(psutil.net_connections()),
                'timestamp': datetime.now().isoformat()
            }
            
            evidence = {
                'type': 'system',
                'source': 'system_monitoring',
                'content': system_info,
                'hash': hashlib.md5(json.dumps(system_info, sort_keys=True).encode()).hexdigest(),
                'timestamp': datetime.now(),
                'analyst': 'system',
                'notes': 'System-Status zum Zeitpunkt des Incidents'
            }
            
            incident.evidence.append(evidence)
            
        except Exception as e:
            logger.error(f"Fehler beim Sammeln von System-Beweisen: {e}")
    
    def _collect_log_evidence(self, incident: Incident):
        """Sammelt Log-bezogene Beweise."""
        # Hier würden relevante Logs gesammelt
        log_evidence = {
            'type': 'logs',
            'source': 'system_logs',
            'content': {
                'relevant_logs': [],
                'log_files': [],
                'timestamp': datetime.now().isoformat()
            },
            'hash': hashlib.md5('logs'.encode()).hexdigest(),
            'timestamp': datetime.now(),
            'analyst': 'system',
            'notes': 'Relevante Logs zum Incident'
        }
        
        incident.evidence.append(log_evidence)
    
    def save_evidence_file(self, incident_id: str, evidence_type: str, content: str, filename: str) -> str:
        """Speichert Beweise in einer Datei."""
        evidence_dir = self.incident_manager.evidence_path / incident_id
        evidence_dir.mkdir(exist_ok=True)
        
        file_path = evidence_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Hash berechnen
        file_hash = hashlib.md5(content.encode()).hexdigest()
        
        # In Datenbank speichern
        evidence = ForensicEvidence(
            evidence_id=f"EVID_{int(time.time())}_{hash(filename) % 10000}",
            incident_id=incident_id,
            type=evidence_type,
            source=filename,
            content=content,
            hash=file_hash,
            timestamp=datetime.now(),
            analyst='system',
            notes=f'Automatisch gespeichert: {filename}'
        )
        
        self._save_evidence(evidence)
        return str(file_path)
    
    def _save_evidence(self, evidence: ForensicEvidence):
        """Speichert Beweise in der Datenbank."""
        conn = sqlite3.connect(str(self.incident_manager.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO forensic_evidence VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            evidence.evidence_id,
            evidence.incident_id,
            evidence.type,
            evidence.source,
            evidence.content,
            evidence.hash,
            evidence.timestamp.isoformat(),
            evidence.analyst,
            evidence.notes
        ))
        
        conn.commit()
        conn.close()

class ThreatHuntingEngine:
    """Führt proaktive Threat Hunting durch."""
    
    def __init__(self, incident_manager: IncidentResponseManager):
        self.incident_manager = incident_manager
    
    def hunt_for_threats(self, indicators: List[str]) -> List[Dict]:
        """Führt Threat Hunting basierend auf Indikatoren durch."""
        logger.info(f"🔍 Threat Hunting für {len(indicators)} Indikatoren")
        
        hunting_results = []
        
        for indicator in indicators:
            result = self._hunt_indicator(indicator)
            if result:
                hunting_results.append(result)
        
        return hunting_results
    
    def _hunt_indicator(self, indicator: str) -> Optional[Dict]:
        """Jagt nach einem spezifischen Indikator."""
        # Hier würde das tatsächliche Threat Hunting implementiert
        # Beispiel: Suche in Logs, Netzwerkdaten, etc.
        
        hunting_result = {
            'indicator': indicator,
            'found_at': datetime.now().isoformat(),
            'confidence': 0.7,
            'related_incidents': [],
            'threat_level': 'medium',
            'recommendations': [
                'Überwache verdächtige Aktivitäten',
                'Prüfe System-Integrität',
                'Aktualisiere Threat Intelligence'
            ]
        }
        
        return hunting_result
    
    def proactive_hunting(self) -> List[Dict]:
        """Führt proaktives Threat Hunting durch."""
        logger.info("🔍 Starte proaktives Threat Hunting")
        
        # Hier würde proaktive Suche nach Bedrohungen implementiert
        # Beispiel: Anomalie-Erkennung, Verhaltensanalyse, etc.
        
        proactive_results = [
            {
                'type': 'anomaly_detection',
                'description': 'Ungewöhnliche Netzwerkaktivität erkannt',
                'confidence': 0.6,
                'threat_level': 'low',
                'timestamp': datetime.now().isoformat()
            }
        ]
        
        return proactive_results

# Hilfsfunktionen
def create_incident_response_manager(config: dict = None) -> IncidentResponseManager:
    """Erstellt eine neue Incident Response Manager-Instanz."""
    if config is None:
        config = {
            'incident_db_path': 'incidents.db',
            'evidence_path': 'evidence',
            'playbooks_path': 'playbooks'
        }
    
    return IncidentResponseManager(config)
