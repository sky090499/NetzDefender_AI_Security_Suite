# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Threat Intelligence API für NetzDefender AI
REST API für MITRE ATT&CK und Threat Intelligence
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
config_path = Path(__file__).parent.parent / 'config'
sys.path.append(str(core_path))
sys.path.append(str(config_path))

try:
    from threat_intelligence import ThreatIntelligenceManager
    from threat_intelligence_config import get_threat_intelligence_config, validate_config
    THREAT_INTELLIGENCE_AVAILABLE = True
except ImportError as e:
    print(f"Threat Intelligence nicht verfügbar: {e}")
    THREAT_INTELLIGENCE_AVAILABLE = False

class ThreatIntelligenceAPI:
    """REST API für das Threat Intelligence System."""
    
    def __init__(self, config: dict):
        self.config = config
        self.app = Flask(__name__)
        CORS(self.app)
        
        # Initialisiere Threat Intelligence Manager
        if THREAT_INTELLIGENCE_AVAILABLE:
            self.threat_manager = ThreatIntelligenceManager(config)
            print("✅ Threat Intelligence API initialisiert")
        else:
            self.threat_manager = None
            print("⚠️  Threat Intelligence API nicht verfügbar")
        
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
                'threat_intelligence_available': THREAT_INTELLIGENCE_AVAILABLE,
                'timestamp': datetime.now().isoformat(),
                'version': '1.0.0'
            })
        
        # MITRE ATT&CK Endpunkte
        @self.app.route('/api/mitre/techniques', methods=['GET'])
        def get_mitre_techniques():
            """Gibt alle verfügbaren MITRE-Techniken zurück."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                # Hole Techniken aus der Datenbank
                conn = self.threat_manager.mitre_attacker.db_path
                # Vereinfachte Implementierung - in der Praxis würde hier die Datenbank abgefragt
                techniques = [
                    {
                        'technique_id': 'T1595.001',
                        'name': 'Port Scan',
                        'tactic': 'TA0043',
                        'severity': 'medium'
                    },
                    {
                        'technique_id': 'T1110',
                        'name': 'Brute Force',
                        'tactic': 'TA0006',
                        'severity': 'high'
                    }
                ]
                
                return jsonify({
                    'techniques': techniques,
                    'count': len(techniques),
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/mitre/tactics', methods=['GET'])
        def get_mitre_tactics():
            """Gibt alle MITRE-Taktiken zurück."""
            tactics = [
                {'tactic_id': 'TA0043', 'name': 'Reconnaissance', 'phase': 1},
                {'tactic_id': 'TA0001', 'name': 'Initial Access', 'phase': 2},
                {'tactic_id': 'TA0002', 'name': 'Execution', 'phase': 3},
                {'tactic_id': 'TA0003', 'name': 'Persistence', 'phase': 4},
                {'tactic_id': 'TA0004', 'name': 'Privilege Escalation', 'phase': 5},
                {'tactic_id': 'TA0005', 'name': 'Defense Evasion', 'phase': 6},
                {'tactic_id': 'TA0006', 'name': 'Credential Access', 'phase': 7},
                {'tactic_id': 'TA0007', 'name': 'Discovery', 'phase': 8},
                {'tactic_id': 'TA0008', 'name': 'Lateral Movement', 'phase': 9},
                {'tactic_id': 'TA0009', 'name': 'Collection', 'phase': 10},
                {'tactic_id': 'TA0011', 'name': 'Command and Control', 'phase': 11},
                {'tactic_id': 'TA0010', 'name': 'Exfiltration', 'phase': 12},
                {'tactic_id': 'TA0040', 'name': 'Impact', 'phase': 13}
            ]
            
            return jsonify({
                'tactics': tactics,
                'count': len(tactics),
                'timestamp': datetime.now().isoformat()
            })
        
        @self.app.route('/api/mitre/classify', methods=['POST'])
        def classify_attack():
            """Klassifiziert einen Angriff nach MITRE ATT&CK."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                # Führe Klassifikation durch
                classification = self.threat_manager.analyze_detection(data)
                
                return jsonify({
                    'classification': classification,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/mitre/classify-test', methods=['GET'])
        def classify_attack_test():
            """Test-Endpunkt für Angriffsklassifikation (GET)."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                # Test-Daten
                test_data = {
                    "type": "port_scan",
                    "source_ip": "192.168.1.100",
                    "ports": [22, 80, 443, 8080, 3389],
                    "volume": 150
                }
                
                # Führe Klassifikation durch
                classification = self.threat_manager.analyze_detection(test_data)
                
                return jsonify({
                    'test_data': test_data,
                    'classification': classification,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Threat Intelligence Endpunkte
        @self.app.route('/api/intelligence/indicator/<indicator_type>/<value>', methods=['GET'])
        def get_intelligence(indicator_type: str, value: str):
            """Holt Threat Intelligence für einen Indikator."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                intelligence = self.threat_manager.get_intelligence(value, indicator_type)
                
                if intelligence:
                    return jsonify({
                        'intelligence': {
                            'indicator_id': intelligence.indicator_id,
                            'type': intelligence.type,
                            'value': intelligence.value,
                            'confidence': intelligence.confidence,
                            'threat_level': intelligence.threat_level,
                            'first_seen': intelligence.first_seen.isoformat(),
                            'last_seen': intelligence.last_seen.isoformat(),
                            'source': intelligence.source,
                            'mitre_techniques': intelligence.mitre_techniques,
                            'tags': intelligence.tags
                        },
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    return jsonify({
                        'intelligence': None,
                        'message': 'Keine Threat Intelligence verfügbar',
                        'timestamp': datetime.now().isoformat()
                    })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/intelligence/analyze', methods=['POST'])
        def analyze_network_data():
            """Analysiert Netzwerkdaten auf Bedrohungen."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Daten bereitgestellt'}), 400
                
                # Führe Analyse durch
                analysis = self.threat_manager.analyze_detection(data)
                
                return jsonify({
                    'analysis': analysis,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Statistiken und Berichte
        @self.app.route('/api/statistics/attacks', methods=['GET'])
        def get_attack_statistics():
            """Gibt Angriffsstatistiken zurück."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                # Hole Zeitraum aus Query-Parametern
                timeframe_days = request.args.get('timeframe', 30, type=int)
                
                # Hole Statistiken
                stats = self.threat_manager.get_statistics(timeframe_days)
                
                return jsonify({
                    'statistics': stats,
                    'timeframe_days': timeframe_days,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/export/mitre-matrix', methods=['GET'])
        def export_mitre_matrix():
            """Exportiert die MITRE ATT&CK Matrix."""
            if not self.threat_manager:
                return jsonify({'error': 'Threat Intelligence nicht verfügbar'}), 503
            
            try:
                # Exportiere Matrix
                output_path = self.threat_manager.export_matrix()
                
                if output_path:
                    return jsonify({
                        'message': 'MITRE Matrix erfolgreich exportiert',
                        'file_path': output_path,
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    return jsonify({'error': 'Export fehlgeschlagen'}), 500
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Konfiguration
        @self.app.route('/api/config', methods=['GET'])
        def get_config():
            """Gibt die aktuelle Konfiguration zurück."""
            try:
                config = get_threat_intelligence_config()
                
                # Entferne sensitive Daten
                for feed_name in config.get('threat_feeds', {}):
                    if 'api_key' in config['threat_feeds'][feed_name]:
                        config['threat_feeds'][feed_name]['api_key'] = '***HIDDEN***'
                
                return jsonify({
                    'config': config,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/config', methods=['POST'])
        def update_config():
            """Aktualisiert die Konfiguration."""
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Keine Konfigurationsdaten bereitgestellt'}), 400
                
                # Validiere Konfiguration
                is_valid, errors = validate_config(data)
                if not is_valid:
                    return jsonify({
                        'error': 'Ungültige Konfiguration',
                        'validation_errors': errors
                    }), 400
                
                # Aktualisiere Konfiguration
                from config.threat_intelligence_config import update_threat_intelligence_config
                update_threat_intelligence_config(data)
                
                return jsonify({
                    'message': 'Konfiguration erfolgreich aktualisiert',
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        # Threat Feeds Status
        @self.app.route('/api/feeds/status', methods=['GET'])
        def get_feeds_status():
            """Gibt den Status aller Threat Feeds zurück."""
            try:
                config = get_threat_intelligence_config()
                feeds_status = {}
                
                for feed_name, feed_config in config.get('threat_feeds', {}).items():
                    feeds_status[feed_name] = {
                        'enabled': feed_config.get('enabled', False),
                        'rate_limit': feed_config.get('rate_limit', 0),
                        'timeout': feed_config.get('timeout', 0),
                        'status': 'active' if feed_config.get('enabled', False) else 'disabled'
                    }
                
                return jsonify({
                    'feeds': feeds_status,
                    'total_feeds': len(feeds_status),
                    'enabled_feeds': len([f for f in feeds_status.values() if f['enabled']]),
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
    
    def run(self, host: str = '0.0.0.0', port: int = 5001, debug: bool = False):
        """Startet die Threat Intelligence API."""
        print(f"🚀 Starte Threat Intelligence API auf {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

def create_threat_intelligence_api(config: dict = None) -> ThreatIntelligenceAPI:
    """Erstellt eine neue Threat Intelligence API-Instanz."""
    if config is None:
        config = get_threat_intelligence_config()
    
    return ThreatIntelligenceAPI(config)

if __name__ == '__main__':
    # Erstelle und starte API
    api = create_threat_intelligence_api()
    api.run(debug=True)
