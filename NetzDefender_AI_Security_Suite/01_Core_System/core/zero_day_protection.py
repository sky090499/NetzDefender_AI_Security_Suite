import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
from pathlib import Path
import numpy as np
from .threat_intelligence import ThreatIntelligenceManager
from .behavioral_analysis import BehavioralAnalyzer
from .sandbox import SandboxAnalyzer

class ZeroDayProtection:
    """
    Erweiterte Zero-Day Protection mit Verhaltensanalyse, Sandboxing und Threat Intelligence.
    Kombiniert mehrere Erkennungsmethoden, um bisher unbekannte Bedrohungen zu identifizieren.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialisiert die Zero-Day Protection.
        
        Args:
            config: Konfigurationsdictionary
        """
        self.config = config
        
        # Initialisiere Komponenten
        self.threat_intel = ThreatIntelligenceManager(config.get('threat_intel', {}))
        self.behavior_analyzer = BehavioralAnalyzer(config.get('behavioral_analysis', {}))
        self.sandbox = SandboxAnalyzer(config.get('sandbox', {}))
        
        # Konfiguration
        self.score_threshold = config.get('score_threshold', 70)  # 0-100
        self.whitelist = set(config.get('whitelist', []))
        self.blacklist = set(config.get('blacklist', []))
        
        # Logging
        self.logger = logging.getLogger('zero_day_protection')
        self.logger.setLevel(logging.INFO)
        
        # Initialisiere Modell
        self._initialize_model()
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analysiert eine Datei auf Zero-Day-Bedrohungen.
        
        Args:
            file_path: Pfad zur zu analysierenden Datei
            
        Returns:
            Analyseergebnis
        """
        result = {
            'file': file_path,
            'timestamp': datetime.utcnow().isoformat(),
            'threat_detected': False,
            'confidence': 0,
            'indicators': [],
            'analysis_steps': []
        }
        
        try:
            # 1. Whitelist/Blacklist prüfen
            file_hash = self._get_file_hash(file_path)
            
            if file_hash in self.whitelist:
                result['analysis_steps'].append({
                    'step': 'whitelist_check',
                    'result': 'safe',
                    'message': 'Datei ist in der Whitelist'
                })
                return result
                
            if file_hash in self.blacklist:
                result.update({
                    'threat_detected': True,
                    'confidence': 100,
                    'analysis_steps': [{
                        'step': 'blacklist_check',
                        'result': 'malicious',
                        'message': 'Datei ist in der Blacklist'
                    }]
                })
                return result
            
            # 2. Statische Analyse mit Threat Intelligence
            ti_result = self._check_threat_intelligence(file_path, file_hash)
            result['analysis_steps'].extend(ti_result.get('analysis_steps', []))
            
            if ti_result.get('threat_detected', False):
                result.update({
                    'threat_detected': True,
                    'confidence': max(result['confidence'], ti_result.get('confidence', 0)),
                    'indicators': result['indicators'] + ti_result.get('indicators', [])
                })
            
            # 3. Verhaltensanalyse
            behavior_result = self._analyze_behavior(file_path)
            result['analysis_steps'].extend(behavior_result.get('analysis_steps', []))
            
            if behavior_result.get('anomaly_detected', False):
                result.update({
                    'threat_detected': True,
                    'confidence': max(result['confidence'], behavior_result.get('confidence', 0)),
                    'indicators': result['indicators'] + behavior_result.get('indicators', [])
                })
            
            # 4. Sandbox-Analyse (wenn nötig)
            if result['confidence'] < self.score_threshold:
                sandbox_result = self._analyze_in_sandbox(file_path)
                result['analysis_steps'].extend(sandbox_result.get('analysis_steps', []))
                
                if sandbox_result.get('malicious', False):
                    result.update({
                        'threat_detected': True,
                        'confidence': max(result['confidence'], sandbox_result.get('score', 0)),
                        'indicators': result['indicators'] + sandbox_result.get('indicators', [])
                    })
            
            # 5. Endgültige Bewertung
            result['threat_detected'] = result['confidence'] >= self.score_threshold
            
            # Bei Bedrohung: Zur Blacklist hinzufügen
            if result['threat_detected'] and file_hash:
                self.blacklist.add(file_hash)
                self._update_blacklist()
            
            return result
            
        except Exception as e:
            self.logger.error(f"Fehler bei der Analyse: {str(e)}")
            result['error'] = str(e)
            return result
    
    def _check_threat_intelligence(self, file_path: str, file_hash: str) -> Dict[str, Any]:
        """Prüft die Datei mit Threat Intelligence."""
        result = {
            'analysis_steps': [],
            'threat_detected': False,
            'confidence': 0,
            'indicators': []
        }
        
        try:
            # Prüfe Hash in Threat Intelligence
            ti_data = self.threat_intel.get_intelligence(file_hash, 'hash')
            
            if ti_data and ti_data.get('threat_level', 'low') != 'low':
                threat_level = ti_data['threat_level']
                confidence = {
                    'low': 30,
                    'medium': 60,
                    'high': 90,
                    'critical': 100
                }.get(threat_level, 0)
                
                result.update({
                    'threat_detected': True,
                    'confidence': confidence,
                    'indicators': [f"Threat Intelligence Match: {threat_level}"]
                })
                
                result['analysis_steps'].append({
                    'step': 'threat_intelligence',
                    'result': 'suspicious',
                    'message': f'Gefunden in Threat Intelligence: {threat_level}',
                    'details': ti_data
                })
            else:
                result['analysis_steps'].append({
                    'step': 'threat_intelligence',
                    'result': 'clean',
                    'message': 'Kein Treffer in Threat Intelligence'
                })
                
        except Exception as e:
            self.logger.error(f"Fehler bei der Threat-Intelligence-Prüfung: {str(e)}")
            result['analysis_steps'].append({
                'step': 'threat_intelligence',
                'result': 'error',
                'message': f'Fehler: {str(e)}'
            })
        
        return result
    
    def _analyze_behavior(self, file_path: str) -> Dict[str, Any]:
        """Analysiert das Verhalten der Datei."""
        result = {
            'analysis_steps': [],
            'anomaly_detected': False,
            'confidence': 0,
            'indicators': []
        }
        
        try:
            # Extrahiere Verhaltensmerkmale (vereinfacht)
            features = self._extract_behavior_features(file_path)
            
            # Analysiere Verhalten
            analysis = self.behavior_analyzer.analyze_behavior(features)
            
            if analysis.get('is_anomaly', False):
                anomaly_score = analysis.get('anomaly_score', 0)
                confidence = int((1 - (1 / (1 + np.exp(-10 * (anomaly_score - 0.5))))) * 100)
                
                result.update({
                    'anomaly_detected': True,
                    'confidence': confidence,
                    'indicators': [f'Anomales Verhalten erkannt (Score: {anomaly_score:.2f})']
                })
                
                result['analysis_steps'].append({
                    'step': 'behavioral_analysis',
                    'result': 'suspicious',
                    'message': 'Anomales Verhalten erkannt',
                    'details': analysis
                })
            else:
                result['analysis_steps'].append({
                    'step': 'behavioral_analysis',
                    'result': 'clean',
                    'message': 'Kein anomales Verhalten erkannt',
                    'details': analysis
                })
                
        except Exception as e:
            self.logger.error(f"Fehler bei der Verhaltensanalyse: {str(e)}")
            result['analysis_steps'].append({
                'step': 'behavioral_analysis',
                'result': 'error',
                'message': f'Fehler: {str(e)}'
            })
        
        return result
    
    def _analyze_in_sandbox(self, file_path: str) -> Dict[str, Any]:
        """Analysiert die Datei in der Sandbox."""
        result = {
            'analysis_steps': [],
            'malicious': False,
            'score': 0,
            'indicators': []
        }
        
        try:
            # Führe Sandbox-Analyse durch
            sandbox_result = self.sandbox.analyze_file(file_path)
            
            if sandbox_result.get('malicious', False) or sandbox_result.get('score', 0) > 50:
                result.update({
                    'malicious': True,
                    'score': sandbox_result.get('score', 0),
                    'indicators': sandbox_result.get('indicators', [])
                })
                
                result['analysis_steps'].append({
                    'step': 'sandbox_analysis',
                    'result': 'suspicious',
                    'message': 'Verdächtiges Verhalten in der Sandbox erkannt',
                    'details': sandbox_result
                })
            else:
                result['analysis_steps'].append({
                    'step': 'sandbox_analysis',
                    'result': 'clean',
                    'message': 'Kein verdächtiges Verhalten in der Sandbox erkannt',
                    'details': sandbox_result
                })
                
        except Exception as e:
            self.logger.error(f"Fehler bei der Sandbox-Analyse: {str(e)}")
            result['analysis_steps'].append({
                'step': 'sandbox_analysis',
                'result': 'error',
                'message': f'Fehler: {str(e)}'
            })
        
        return result
    
    def _extract_behavior_features(self, file_path: str) -> Dict[str, Any]:
        """Extrahiert Verhaltensmerkmale aus der Datei."""
        # Vereinfachte Extraktion - in der Praxis komplexer
        file_size = Path(file_path).stat().st_size
        
        return {
            'file_size': file_size,
            'entropy': self._calculate_entropy(file_path),
            'imports_count': 0,  # Würde tatsächliche Importe zählen
            'sections_count': 0,  # Für PE/ELF-Dateien
            'is_packed': False,   # Würde Packer-Erkennung durchführen
            'has_certificate': False  # Würde Zertifikate prüfen
        }
    
    def _calculate_entropy(self, file_path: str) -> float:
        """Berechnet die Entropie einer Datei."""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
                
            if not data:
                return 0.0
                
            entropy = 0.0
            for x in range(256):
                p_x = float(data.count(x)) / len(data)
                if p_x > 0:
                    entropy += - p_x * np.log2(p_x)
                    
            return entropy
            
        except Exception:
            return 0.0
    
    def _get_file_hash(self, file_path: str) -> str:
        """Berechnet den SHA-256 Hash einer Datei."""
        import hashlib
        
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def _initialize_model(self):
        """Initialisiert das ML-Modell."""
        # Hier würde das Modell geladen oder trainiert werden
        pass
    
    def _update_blacklist(self):
        """Aktualisiert die Blacklist."""
        # Hier würde die Blacklist persistent gespeichert werden
        pass

# Beispielverwendung
if __name__ == "__main__":
    # Konfiguration
    config = {
        'score_threshold': 70,
        'whitelist': [],
        'blacklist': [],
        'threat_intel': {
            # Konfiguration für Threat Intelligence
        },
        'behavioral_analysis': {
            'model_path': 'models/behavioral_model.joblib',
            'scaler_path': 'models/behavioral_scaler.joblib'
        },
        'sandbox': {
            'sandbox_dir': '/tmp/sandbox',
            'timeout_seconds': 30
        }
    }
    
    # Zero-Day Protection initialisieren
    zdp = ZeroDayProtection(config)
    
    # Datei analysieren
    result = zdp.analyze_file('/pfad/zur/verdaechtigen_datei.exe')
    print(json.dumps(result, indent=2))
