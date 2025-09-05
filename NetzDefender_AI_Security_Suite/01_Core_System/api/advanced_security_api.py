from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from pathlib import Path
import logging
from datetime import datetime
from core.zero_day_protection import ZeroDayProtection
from core.behavioral_analysis import BehavioralAnalyzer
from core.sandbox import SandboxAnalyzer

class AdvancedSecurityAPI:
    """
    API für erweiterte Sicherheitsfunktionen wie Zero-Day Protection,
    Verhaltensanalyse und Sandboxing.
    """
    
    def __init__(self, config: dict):
        """
        Initialisiert die Advanced Security API.
        
        Args:
            config: Konfigurationsdictionary
        """
        self.config = config
        self.app = Flask(__name__)
        CORS(self.app)
        
        # Initialisiere Komponenten
        self.zero_day_protection = ZeroDayProtection(config.get('zero_day_protection', {}))
        self.behavior_analyzer = BehavioralAnalyzer(config.get('behavioral_analysis', {}))
        self.sandbox = SandboxAnalyzer(config.get('sandbox', {}))
        
        # Konfiguriere Upload-Ordner
        self.upload_folder = Path(config.get('upload_folder', 'uploads'))
        self.upload_folder.mkdir(parents=True, exist_ok=True)
        
        # Konfiguriere Logging
        self._setup_logging()
        
        # Registriere API-Endpunkte
        self._register_routes()
    
    def _setup_logging(self):
        """Konfiguriert das Logging."""
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'advanced_security.log'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger('advanced_security_api')
    
    def _register_routes(self):
        """Registriert die API-Endpunkte."""
        
        @self.app.route('/api/security/analyze/file', methods=['POST'])
        def analyze_file():
            """Analysiert eine hochgeladene Datei."""
            if 'file' not in request.files:
                return jsonify({'error': 'Keine Datei hochgeladen'}), 400
                
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'Keine Datei ausgewählt'}), 400
            
            try:
                # Speichere die Datei temporär
                file_path = self.upload_folder / file.filename
                file.save(file_path)
                
                # Führe Analyse durch
                result = self.zero_day_protection.analyze_file(str(file_path))
                
                # Lösche die temporäre Datei
                file_path.unlink(missing_ok=True)
                
                return jsonify(result)
                
            except Exception as e:
                self.logger.error(f"Fehler bei der Dateianalyse: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/security/analyze/behavior', methods=['POST'])
        def analyze_behavior():
            """Analysiert Verhaltensdaten."""
            data = request.get_json()
            
            if not data or 'features' not in data:
                return jsonify({'error': 'Keine Verhaltensdaten angegeben'}), 400
            
            try:
                result = self.behavior_analyzer.analyze_behavior(data['features'])
                return jsonify(result)
                
            except Exception as e:
                self.logger.error(f"Fehler bei der Verhaltensanalyse: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/security/sandbox/analyze', methods=['POST'])
        def sandbox_analyze():
            """Analysiert eine Datei in der Sandbox."""
            if 'file' not in request.files:
                return jsonify({'error': 'Keine Datei hochgeladen'}), 400
                
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'Keine Datei ausgewählt'}), 400
            
            try:
                # Speichere die Datei temporär
                file_path = self.upload_folder / file.filename
                file.save(file_path)
                
                # Führe Sandbox-Analyse durch
                result = self.sandbox.analyze_file(str(file_path))
                
                # Lösche die temporäre Datei
                file_path.unlink(missing_ok=True)
                
                return jsonify(result)
                
            except Exception as e:
                self.logger.error(f"Fehler bei der Sandbox-Analyse: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/security/whitelist', methods=['GET', 'POST', 'DELETE'])
        def manage_whitelist():
            """Verwaltet die Whitelist."""
            if request.method == 'GET':
                # Whitelist abrufen
                return jsonify({
                    'whitelist': list(self.zero_day_protection.whitelist)
                })
                
            elif request.method == 'POST':
                # Zur Whitelist hinzufügen
                data = request.get_json()
                if not data or 'hash' not in data:
                    return jsonify({'error': 'Kein Hash angegeben'}), 400
                    
                self.zero_day_protection.whitelist.add(data['hash'])
                return jsonify({'status': 'success', 'message': 'Zur Whitelist hinzugefügt'})
                
            elif request.method == 'DELETE':
                # Aus Whitelist entfernen
                data = request.get_json()
                if not data or 'hash' not in data:
                    return jsonify({'error': 'Kein Hash angegeben'}), 400
                    
                if data['hash'] in self.zero_day_protection.whitelist:
                    self.zero_day_protection.whitelist.remove(data['hash'])
                    return jsonify({'status': 'success', 'message': 'Aus Whitelist entfernt'})
                else:
                    return jsonify({'error': 'Hash nicht in Whitelist gefunden'}), 404
        
        @self.app.route('/api/security/blacklist', methods=['GET', 'POST', 'DELETE'])
        def manage_blacklist():
            """Verwaltet die Blacklist."""
            if request.method == 'GET':
                # Blacklist abrufen
                return jsonify({
                    'blacklist': list(self.zero_day_protection.blacklist)
                })
                
            elif request.method == 'POST':
                # Zur Blacklist hinzufügen
                data = request.get_json()
                if not data or 'hash' not in data:
                    return jsonify({'error': 'Kein Hash angegeben'}), 400
                    
                self.zero_day_protection.blacklist.add(data['hash'])
                return jsonify({'status': 'success', 'message': 'Zur Blacklist hinzugefügt'})
                
            elif request.method == 'DELETE':
                # Aus Blacklist entfernen
                data = request.get_json()
                if not data or 'hash' not in data:
                    return jsonify({'error': 'Kein Hash angegeben'}), 400
                    
                if data['hash'] in self.zero_day_protection.blacklist:
                    self.zero_day_protection.blacklist.remove(data['hash'])
                    return jsonify({'status': 'success', 'message': 'Aus Blacklist entfernt'})
                else:
                    return jsonify({'error': 'Hash nicht in Blacklist gefunden'}), 404
        
        @self.app.route('/api/security/status', methods=['GET'])
        def get_status():
            """Gibt den Status des Dienstes zurück."""
            return jsonify({
                'status': 'running',
                'timestamp': datetime.utcnow().isoformat(),
                'version': '1.0.0',
                'components': {
                    'zero_day_protection': 'active',
                    'behavioral_analysis': 'active',
                    'sandbox': 'active'
                }
            })
    
    def run(self, host: str = '0.0.0.0', port: int = 5005, debug: bool = False):
        """Startet den API-Server."""
        self.logger.info(f"Starte Advanced Security API auf {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

# Beispielverwendung
if __name__ == "__main__":
    # Konfiguration
    config = {
        'upload_folder': 'uploads',
        'zero_day_protection': {
            'score_threshold': 70,
            'whitelist': [],
            'blacklist': []
        },
        'behavioral_analysis': {
            'model_path': 'models/behavioral_model.joblib',
            'scaler_path': 'models/behavioral_scaler.joblib',
            'anomaly_threshold': -0.3
        },
        'sandbox': {
            'sandbox_dir': '/tmp/netzdefender_sandbox',
            'timeout_seconds': 30,
            'max_file_size_mb': 50
        }
    }
    
    # API starten
    api = AdvancedSecurityAPI(config)
    api.run(debug=True)
