# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Incident Response API für NetzDefender AI
REST API für Advanced Incident Response, Playbooks und Forensik
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import json
from typing import Dict, Any, Optional
from pathlib import Path
import sys

# Füge die notwendigen Pfade hinzu
core_path = Path(__file__).parent.parent / 'core'
sys.path.append(str(core_path))

try:
    from incident_response import (
        IncidentResponseManager, 
        Incident, 
        IncidentSeverity, 
        IncidentStatus,
        ResponsePlaybook,
        create_incident_response_manager
    )
    INCIDENT_RESPONSE_AVAILABLE = True
except ImportError as e:
    print(f"Incident Response nicht verfügbar: {e}")
    INCIDENT_RESPONSE_AVAILABLE = False

class IncidentResponseAPI:
    """REST API für das Incident Response System."""
    
    def __init__(self, config: dict):
        self.config = config
        self.app = Flask(__name__)
        CORS(self.app)
        
        # Initialisiere Incident Response Manager
        if INCIDENT_RESPONSE_AVAILABLE:
            self.incident_manager = create_incident_response_manager(config)
            print("✅ Incident Response API initialisiert")
        else:
            self.incident_manager = None
            print("⚠️  Incident Response API nicht verfügbar")
        
        # Registriere API-Routen
        self._register_routes()
    
    def _register_routes(self):
        """Registriert alle API-Routen."""
        
        # Health Check
        @self.app.route('/health', methods=['GET'])
        def health_check():
            """Überprüft den API-Status."""
            return jsonify({
                'status': 'healthy',
                'incident_response_available': INCIDENT_RESPONSE_AVAILABLE,
                'timestamp': datetime.now().isoformat(),
                'version': '1.0.0'
            })
        
        # Incident Management
        @self.app.route('/api/incidents', methods=['POST'])
        def create_incident():
            """Erstellt einen neuen Incident."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                # Erstelle Incident
                incident = self.incident_manager.create_incident(data)
                
                return jsonify({
                    'incident': {
                        'incident_id': incident.incident_id,
                        'title': incident.title,
                        'severity': incident.severity.value,
                        'status': incident.status.value,
                        'source_ip': incident.source_ip,
                        'target_ip': incident.target_ip,
                        'detection_time': incident.detection_time.isoformat(),
                        'mitre_techniques': incident.mitre_techniques,
                        'response_actions': incident.response_actions,
                        'timeline': incident.timeline,
                        'evidence': incident.evidence
                    },
                    'message': 'Incident erfolgreich erstellt',
                    'timestamp': datetime.now().isoformat()
                }), 201
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/incidents', methods=['GET'])
        def get_incidents():
            """Gibt alle Incidents zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                # Filter-Parameter
                status = request.args.get('status')
                severity = request.args.get('severity')
                limit = request.args.get('limit', 100, type=int)
                
                # Hole Incidents
                if status:
                    status_enum = IncidentStatus(status)
                    incidents = self.incident_manager.get_all_incidents(status_enum)
                else:
                    incidents = self.incident_manager.get_all_incidents()
                
                # Filter nach Schwere
                if severity:
                    incidents = [inc for inc in incidents if inc.severity.value == severity]
                
                # Limit anwenden
                incidents = incidents[:limit]
                
                # Konvertiere zu JSON
                incidents_json = []
                for incident in incidents:
                    incidents_json.append({
                        'incident_id': incident.incident_id,
                        'title': incident.title,
                        'description': incident.description,
                        'severity': incident.severity.value,
                        'status': incident.status.value,
                        'source_ip': incident.source_ip,
                        'target_ip': incident.target_ip,
                        'detection_time': incident.detection_time.isoformat(),
                        'first_seen': incident.first_seen.isoformat(),
                        'last_seen': incident.last_seen.isoformat(),
                        'mitre_techniques': incident.mitre_techniques,
                        'indicators': incident.indicators,
                        'affected_assets': incident.affected_assets,
                        'response_actions': incident.response_actions,
                        'assigned_analyst': incident.assigned_analyst,
                        'created_at': incident.created_at.isoformat(),
                        'updated_at': incident.updated_at.isoformat()
                    })
                
                return jsonify({
                    'incidents': incidents_json,
                    'count': len(incidents_json),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/incidents/<incident_id>', methods=['GET'])
        def get_incident(incident_id: str):
            """Gibt einen spezifischen Incident zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                incident = self.incident_manager.get_incident(incident_id)
                
                if not incident:
                    return jsonify({'error': 'Incident nicht gefunden'}), 404
                
                return jsonify({
                    'incident': {
                        'incident_id': incident.incident_id,
                        'title': incident.title,
                        'description': incident.description,
                        'severity': incident.severity.value,
                        'status': incident.status.value,
                        'source_ip': incident.source_ip,
                        'target_ip': incident.target_ip,
                        'detection_time': incident.detection_time.isoformat(),
                        'first_seen': incident.first_seen.isoformat(),
                        'last_seen': incident.last_seen.isoformat(),
                        'mitre_techniques': incident.mitre_techniques,
                        'indicators': incident.indicators,
                        'affected_assets': incident.affected_assets,
                        'response_actions': incident.response_actions,
                        'timeline': incident.timeline,
                        'evidence': incident.evidence,
                        'assigned_analyst': incident.assigned_analyst,
                        'notes': incident.notes,
                        'created_at': incident.created_at.isoformat(),
                        'updated_at': incident.updated_at.isoformat()
                    },
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/incidents/<incident_id>/status', methods=['PUT'])
        def update_incident_status(incident_id: str):
            """Aktualisiert den Status eines Incidents."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                new_status = data.get('status')
                analyst = data.get('analyst', 'unknown')
                notes = data.get('notes')
                
                if not new_status:
                    return jsonify({'error': 'Neuer Status nicht angegeben'}), 400
                
                # Validiere Status
                try:
                    status_enum = IncidentStatus(new_status)
                except ValueError:
                    return jsonify({'error': 'Ungültiger Status'}), 400
                
                # Aktualisiere Status
                self.incident_manager.update_incident_status(incident_id, status_enum, analyst, notes)
                
                return jsonify({
                    'message': f'Incident Status erfolgreich aktualisiert zu {new_status}',
                    'incident_id': incident_id,
                    'new_status': new_status,
                    'analyst': analyst,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Response Playbooks
        @self.app.route('/api/playbooks', methods=['GET'])
        def get_playbooks():
            """Gibt alle Response-Playbooks zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                playbooks = self.incident_manager.get_playbooks()
                
                playbooks_json = []
                for playbook in playbooks:
                                    # Konvertiere Actions zu serialisierbarem Format
                actions_serializable = []
                for action in playbook.actions:
                    action_dict = {
                        'action': action.get('action'),
                        'parameters': action.get('parameters', {})
                    }
                    actions_serializable.append(action_dict)
                
                # Konvertiere Conditions zu serialisierbarem Format
                conditions_serializable = []
                for condition in playbook.conditions:
                    condition_dict = {
                        'field': condition.get('field'),
                        'operator': condition.get('operator'),
                        'value': condition.get('value')
                    }
                    conditions_serializable.append(condition_dict)
                
                playbooks_json.append({
                    'playbook_id': playbook.playbook_id,
                    'name': playbook.name,
                    'description': playbook.description,
                    'triggers': playbook.triggers,
                    'severity_threshold': playbook.severity_threshold.value,
                    'actions': actions_serializable,
                    'conditions': conditions_serializable,
                    'enabled': playbook.enabled,
                    'created_at': playbook.created_at.isoformat(),
                    'updated_at': playbook.updated_at.isoformat()
                })
                
                return jsonify({
                    'playbooks': playbooks_json,
                    'count': len(playbooks_json),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/playbooks/<playbook_id>', methods=['GET'])
        def get_playbook(playbook_id: str):
            """Gibt ein spezifisches Response-Playbook zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                playbooks = self.incident_manager.get_playbooks()
                playbook = next((p for p in playbooks if p.playbook_id == playbook_id), None)
                
                if not playbook:
                    return jsonify({'error': 'Playbook nicht gefunden'}), 404
                
                return jsonify({
                    'playbook': {
                        'playbook_id': playbook.playbook_id,
                        'name': playbook.name,
                        'description': playbook.description,
                        'triggers': playbook.triggers,
                        'severity_threshold': playbook.severity_threshold.value,
                        'actions': playbook.actions,
                        'conditions': playbook.conditions,
                        'enabled': playbook.enabled,
                        'created_at': playbook.created_at.isoformat(),
                        'updated_at': playbook.updated_at.isoformat()
                    },
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Forensik
        @self.app.route('/api/incidents/<incident_id>/evidence', methods=['GET'])
        def get_incident_evidence(incident_id: str):
            """Gibt alle Beweise für einen Incident zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                incident = self.incident_manager.get_incident(incident_id)
                
                if not incident:
                    return jsonify({'error': 'Incident nicht gefunden'}), 404
                
                return jsonify({
                    'incident_id': incident_id,
                    'evidence': incident.evidence,
                    'evidence_count': len(incident.evidence),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/incidents/<incident_id>/evidence', methods=['POST'])
        def add_evidence(incident_id: str):
            """Fügt neue Beweise zu einem Incident hinzu."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                evidence_type = data.get('type')
                content = data.get('content')
                filename = data.get('filename', f'evidence_{int(datetime.now().timestamp())}.txt')
                
                if not evidence_type or not content:
                    return jsonify({'error': 'Typ und Inhalt sind erforderlich'}), 400
                
                # Speichere Beweise
                file_path = self.incident_manager.forensics_engine.save_evidence_file(
                    incident_id, evidence_type, content, filename
                )
                
                return jsonify({
                    'message': 'Beweise erfolgreich hinzugefügt',
                    'incident_id': incident_id,
                    'evidence_type': evidence_type,
                    'filename': filename,
                    'file_path': file_path,
                    'timestamp': datetime.now().isoformat()
                }), 201
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Threat Hunting
        @self.app.route('/api/threat-hunting/hunt', methods=['POST'])
        def hunt_threats():
            """Führt Threat Hunting basierend auf Indikatoren durch."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                indicators = data.get('indicators', [])
                
                if not indicators:
                    return jsonify({'error': 'Keine Indikatoren bereitgestellt'}), 400
                
                # Führe Threat Hunting durch
                hunting_results = self.incident_manager.threat_hunting.hunt_for_threats(indicators)
                
                return jsonify({
                    'indicators': indicators,
                    'hunting_results': hunting_results,
                    'results_count': len(hunting_results),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/threat-hunting/proactive', methods=['GET'])
        def proactive_hunting():
            """Führt proaktives Threat Hunting durch."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                # Führe proaktives Hunting durch
                results = self.incident_manager.threat_hunting.proactive_hunting()
                
                return jsonify({
                    'hunting_type': 'proactive',
                    'results': results,
                    'results_count': len(results),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Statistiken
        @self.app.route('/api/statistics/incidents', methods=['GET'])
        def get_incident_statistics():
            """Gibt Statistiken über Incidents zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                # Zeitraum aus Query-Parametern
                timeframe_days = request.args.get('timeframe', 30, type=int)
                
                # Hole Statistiken
                stats = self.incident_manager.get_incident_statistics(timeframe_days)
                
                return jsonify({
                    'statistics': stats,
                    'timeframe_days': timeframe_days,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Timeline
        @self.app.route('/api/incidents/<incident_id>/timeline', methods=['GET'])
        def get_incident_timeline(incident_id: str):
            """Gibt die Timeline eines Incidents zurück."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                incident = self.incident_manager.get_incident(incident_id)
                
                if not incident:
                    return jsonify({'error': 'Incident nicht gefunden'}), 404
                
                # Konvertiere Timeline zu serialisierbarem Format
                timeline_serializable = []
                for entry in incident.timeline:
                    timeline_entry = {
                        'timestamp': entry.get('timestamp'),
                        'event_type': entry.get('event_type'),
                        'description': entry.get('description'),
                        'data': entry.get('data')
                    }
                    timeline_serializable.append(timeline_entry)
                
                return jsonify({
                    'incident_id': incident_id,
                    'timeline': timeline_serializable,
                    'timeline_count': len(timeline_serializable),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Test-Endpunkte
        @self.app.route('/api/test/create-incident', methods=['GET'])
        def test_create_incident():
            """Test-Endpunkt zum Erstellen eines Beispiel-Incidents."""
            if not self.incident_manager:
                return jsonify({'error': 'Incident Response nicht verfügbar'}), 503
            
            try:
                # Test-Daten für Port-Scan
                test_data = {
                    'title': 'Port Scan Erkennung',
                    'description': 'Verdächtiger Port-Scan von externer IP erkannt',
                    'source_ip': '203.0.113.45',
                    'target_ip': '192.168.1.100',
                    'mitre_techniques': ['T1595.001'],
                    'indicators': ['Port 22', 'Port 80', 'Port 443'],
                    'affected_assets': ['Web-Server', 'SSH-Service'],
                    'volume': 150,
                    'confidence': 0.85
                }
                
                # Erstelle Incident
                incident = self.incident_manager.create_incident(test_data)
                
                # Konvertiere Incident zu serialisierbarem Dict
                incident_dict = {
                    'incident_id': incident.incident_id,
                    'title': incident.title,
                    'description': incident.description,
                    'severity': incident.severity.value,
                    'status': incident.status.value,
                    'source_ip': incident.source_ip,
                    'target_ip': incident.target_ip,
                    'detection_time': incident.detection_time.isoformat(),
                    'first_seen': incident.first_seen.isoformat(),
                    'last_seen': incident.last_seen.isoformat(),
                    'mitre_techniques': incident.mitre_techniques,
                    'indicators': incident.indicators,
                    'affected_assets': incident.affected_assets,
                    'response_actions': incident.response_actions,
                    'assigned_analyst': incident.assigned_analyst,
                    'created_at': incident.created_at.isoformat(),
                    'updated_at': incident.updated_at.isoformat()
                }
                
                return jsonify({
                    'message': 'Test-Incident erfolgreich erstellt',
                    'incident': incident_dict,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Fehlerbehandlung
        @self.app.errorhandler(404)
        def not_found(error):
            return jsonify({'error': 'Endpoint nicht gefunden'}), 404
        
        @self.app.errorhandler(500)
        def internal_error(error):
            return jsonify({'error': 'Interner Server-Fehler'}), 500
    
    def run(self, host: str = '0.0.0.0', port: int = 5002, debug: bool = False):
        """Startet die Incident Response API."""
        print(f"🚀 Starte Incident Response API auf {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

def create_incident_response_api(config: dict = None) -> IncidentResponseAPI:
    """Erstellt eine neue Incident Response API-Instanz."""
    if config is None:
        config = {
            'incident_db_path': 'incidents.db',
            'evidence_path': 'evidence',
            'playbooks_path': 'playbooks'
        }
    
    return IncidentResponseAPI(config)

if __name__ == '__main__':
    # Erstelle und starte API
    api = create_incident_response_api()
    api.run(debug=True)
