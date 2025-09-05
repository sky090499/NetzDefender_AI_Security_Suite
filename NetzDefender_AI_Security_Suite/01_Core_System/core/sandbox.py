import os
import tempfile
import subprocess
import hashlib
import json
from typing import Dict, Any, Optional
import logging
from pathlib import Path

class SandboxAnalyzer:
    """
    Sandbox zur Analyse von verdächtigen Dateien und URLs.
    Führt Dateien in einer isolierten Umgebung aus und analysiert ihr Verhalten.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialisiert die Sandbox mit Konfiguration.
        
        Args:
            config: Konfigurationsdictionary mit Einstellungen für die Sandbox
        """
        self.config = config
        # Standard-Sandbox-Verzeichnis für Windows
        self.sandbox_dir = Path(config.get('sandbox_dir', 'sandbox'))
        self.timeout = config.get('timeout_seconds', 30)
        self.max_file_size = config.get('max_file_size_mb', 50) * 1024 * 1024  # in Bytes
        
        # Erstelle Sandbox-Verzeichnis falls nicht vorhanden
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup Logging
        self.logger = logging.getLogger('sandbox')
        self.logger.setLevel(logging.INFO)
        
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analysiert eine Datei in der Sandbox.
        
        Args:
            file_path: Pfad zur zu analysierenden Datei
            
        Returns:
            Dictionary mit Analyseergebnissen
        """
        if not os.path.exists(file_path):
            return {"error": f"Datei nicht gefunden: {file_path}", "malicious": False}
            
        # Dateigröße überprüfen
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            return {"error": f"Datei zu groß (max {self.max_file_size/1024/1024}MB)", "malicious": False}
        
        # Datei-Hash berechnen
        file_hash = self._calculate_hash(file_path)
        
        # Temporäres Verzeichnis für die Analyse erstellen
        with tempfile.TemporaryDirectory(dir=str(self.sandbox_dir)) as temp_dir:
            temp_path = Path(temp_dir)
            
            # Datei in die Sandbox kopieren
            target_path = temp_path / os.path.basename(file_path)
            with open(file_path, 'rb') as src, open(target_path, 'wb') as dst:
                dst.write(src.read())
            
            # Dateirechte anpassen
            os.chmod(target_path, 0o755)
            
            # Führe die Datei in der Sandbox aus
            execution_result = self._execute_file(str(target_path))
            
            # Analysiere das Verhalten
            analysis_result = self._analyze_behavior(str(target_path), execution_result)
            
            # Kombiniere die Ergebnisse
            result = {
                'file_name': os.path.basename(file_path),
                'file_size': file_size,
                'file_hash': file_hash,
                'sandbox_dir': str(temp_path),
                'execution': execution_result,
                'analysis': analysis_result,
                'score': analysis_result.get('score', 0),
                'suspicious': analysis_result.get('suspicious', False),
                'indicators': analysis_result.get('indicators', []),
                'malicious': analysis_result.get('score', 0) > 70  # Höhere Schwelle für böswillige Dateien
            }
            
            # Debug-Ausgabe
            self.logger.info(f'Analyseergebnis: Score={result["score"]}, Suspicious={result["suspicious"]}')
            
            return result
    
    def analyze_url(self, url: str) -> Dict[str, Any]:
        """
        Analysiert eine URL in der Sandbox.
        
        Args:
            url: Zu analysierende URL
            
        Returns:
            Dictionary mit Analyseergebnissen
        """
        # Hier würde die URL-Analyse implementiert werden
        # Z.B. mit einem isolierten Browser wie Selenium in einem Docker-Container
        
        return {
            'url': url,
            'analysis': 'URL-Analyse noch nicht implementiert',
            'malicious': False
        }
    
    def _execute_file(self, file_path: str) -> Dict[str, Any]:
        """
        Führt eine Datei in der Sandbox aus und analysiert das Verhalten.
        
        Args:
            file_path: Pfad zur auszuführenden Datei
            
        Returns:
            Dictionary mit Analyseergebnissen
        """
        result = {
            'executed': False,
            'output': '',
            'error': '',
            'return_code': -1,
            'file_operations': [],
            'processes': [],
            'network_activity': []
        }
        
        try:
            # Bestimme den Interpreter basierend auf der Dateiendung
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.py':
                cmd = ['python', file_path]
            elif file_ext in ['.exe', '.bat', '.cmd']:
                cmd = [file_path]
            else:
                return {'error': f'Nicht unterstützter Dateityp: {file_ext}', 'malicious': False}
            
            # Führe die Datei in einem separaten Prozess aus
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(self.sandbox_dir),
                shell=True,
                text=True
            )
            
            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
                result['output'] = stdout
                result['error'] = stderr
                result['return_code'] = process.returncode
                result['executed'] = True
                
            except subprocess.TimeoutExpired:
                process.kill()
                result['error'] = 'Ausführungszeit überschritten'
                
        except Exception as e:
            result['error'] = str(e)
            
        return result
    
    def _analyze_behavior(self, file_path: str, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analysiert das Verhalten einer ausgeführten Datei.
        
        Args:
            file_path: Pfad zur analysierten Datei
            execution_result: Ergebnisse der Ausführung
            
        Returns:
            Dictionary mit Analyseergebnissen
        """
        result = {
            'suspicious': False,
            'indicators': [],
            'score': 0,
            'file_operations': execution_result.get('file_operations', []),
            'processes': execution_result.get('processes', []),
            'network_activity': execution_result.get('network_activity', [])
        }
        
        # Lese den Inhalt der Datei für eine statische Analyse
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                file_content = f.read().lower()
                
            # Suche nach verdächtigen Mustern im Code
            suspicious_patterns = {
                'os.system': 10,
                'subprocess.call': 15,
                'subprocess.Popen': 20,
                'eval(': 30,
                'exec(': 30,
                'base64.b64decode': 25,
                'urllib.request.urlopen': 15,
                'socket.socket': 20,
                'import os': 5,
                'import sys': 5,
                'import base64': 10,
                'import urllib': 10,
                'import socket': 10,
                'import ctypes': 20,
                'import ctypes.wintypes': 25
            }
            
            for pattern, score in suspicious_patterns.items():
                if pattern in file_content:
                    result['score'] += score
                    result['indicators'].append(f'Verdächtiges Muster gefunden: {pattern} (Punkte: {score})')
                    
        except Exception as e:
            self.logger.warning(f'Fehler bei der statischen Analyse: {str(e)}')
        
        # Datei-Hash berechnen
        file_hash = self._calculate_hash(file_path)
        
        # Einfache Heuristiken für verdächtiges Verhalten
        if execution_result.get('return_code', 0) != 0 and execution_result.get('return_code') is not None:
            result['indicators'].append(f'Fehlerhafter Rückgabecode: {execution_result["return_code"]}')
            result['score'] += 10
            
        if execution_result.get('error'):
            error_msg = str(execution_result['error'])
            result['indicators'].append(f'Fehler bei der Ausführung: {error_msg[:200]}')
            result['score'] += 5
            
        # Wenn die Ausführung erfolgreich war, aber keine Ausgabe erzeugt wurde
        if execution_result.get('executed') and not execution_result.get('output') and not execution_result.get('error'):
            result['indicators'].append('Keine Ausgabe erzeugt')
            result['score'] += 5
            
        # Bestimme, ob die Datei als verdächtig eingestuft wird (Schwelle auf 50 Punkte gesetzt)
        result['suspicious'] = result['score'] >= 50
        
        return result
        
    def _calculate_hash(self, file_path: str) -> str:
        """
        Berechnet den SHA-256-Hash einer Datei.
        
        Args:
            file_path: Pfad zur Datei
            
        Returns:
            Hex-Repräsentation des Hashs
        """
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                # Lese die Datei in Blöcken, um große Dateien zu verarbeiten
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            self.logger.error(f"Fehler beim Berechnen des Hashs: {str(e)}")
            return ""

# Beispielverwendung
if __name__ == "__main__":
    config = {
        'sandbox_dir': 'C:\\Users\\lautc\\OneDrive\\Desktop\\Projekt Ki\\Server fertig\\NetzDefender_AI_Security_Suite\\01_Core_System\\core\\sandbox',
        'timeout_seconds': 30,
        'max_file_size_mb': 50
    }
    
    sandbox = SandboxAnalyzer(config)
    
    # Beispiel: Datei analysieren
    result = sandbox.analyze_file('/pfad/zur/verdaechtigen_datei.exe')
    print(json.dumps(result, indent=2))
