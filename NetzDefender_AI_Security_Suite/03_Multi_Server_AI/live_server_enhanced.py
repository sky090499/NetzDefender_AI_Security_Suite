# 🛡️ NetzDefender AI - Enhanced Live Server mit Auto-Update
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🔄 Live-Server der sich automatisch mit neuen KI-Modellen aktualisiert

import threading
import time
import json
import pickle
import hashlib
import os
import shutil
from datetime import datetime
from flask import Flask, request, jsonify
from cryptography.fernet import Fernet
import sqlite3

class EnhancedLiveServer:
    def __init__(self, config):
        self.config = config
        self.running = False
        self.current_model = None
        self.model_version = "initial_v1.0"
        self.model_accuracy = 0.75  # Basis-Genauigkeit
        
        # Flask-App für API
        self.app = Flask(__name__)
        self.setup_api_routes()
        
        # Modell-Pfade
        self.models_path = "live_models"
        self.backups_path = "model_backups"
        self.current_model_path = os.path.join(self.models_path, "current_model.pkl")
        
        os.makedirs(self.models_path, exist_ok=True)
        os.makedirs(self.backups_path, exist_ok=True)
        
        # Verschlüsselung
        self.encryption_key = self._load_encryption_key()
        self.cipher = Fernet(self.encryption_key) if self.encryption_key else None
        
        # Live-Server Datenbank
        self.live_db = "live_server.db"
        self._init_live_database()
        
        # Performance-Metriken
        self.performance_stats = {
            "detections_today": 0,
            "false_positives": 0,
            "true_positives": 0,
            "model_updates": 0,
            "uptime_start": datetime.now().isoformat()
        }
        
        # Lade aktuelles Modell
        self._load_current_model()
        
        print("[LIVE-SERVER] Enhanced Live Server initialisiert")
    
    def _init_live_database(self):
        """Initialisiert Live-Server Datenbank."""
        conn = sqlite3.connect(self.live_db)
        cursor = conn.cursor()
        
        # Tabelle für Modell-Historie
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS model_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_version TEXT,
                accuracy REAL,
                update_timestamp TEXT,
                update_source TEXT,
                performance_before REAL,
                performance_after REAL,
                rollback_performed BOOLEAN DEFAULT 0
            )
        ''')
        
        # Tabelle für Live-Detections
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS live_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                source_ip TEXT,
                attack_type TEXT,
                confidence REAL,
                model_version TEXT,
                blocked BOOLEAN,
                false_positive BOOLEAN DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_encryption_key(self):
        """Lädt Verschlüsselungsschlüssel."""
        key_file = "model_sync_key.key"
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        return None
    
    def _load_current_model(self):
        """Lädt aktuelles KI-Modell."""
        if os.path.exists(self.current_model_path):
            try:
                with open(self.current_model_path, 'rb') as f:
                    self.current_model = pickle.load(f)
                print(f"[LIVE-SERVER] ✅ Modell geladen: {self.model_version}")
            except Exception as e:
                print(f"[LIVE-SERVER] ❌ Fehler beim Laden des Modells: {e}")
                self._load_fallback_model()
        else:
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Lädt Fallback-Modell wenn kein aktuelles verfügbar."""
        print("[LIVE-SERVER] 🔄 Lade Fallback-Modell...")
        
        # Simuliere einfaches Fallback-Modell
        class FallbackModel:
            def predict(self, data):
                # Einfache Regel-basierte Erkennung
                if 'sql' in str(data).lower() or 'union' in str(data).lower():
                    return {'threat_detected': True, 'confidence': 0.8, 'attack_type': 'sql_injection'}
                elif 'script' in str(data).lower():
                    return {'threat_detected': True, 'confidence': 0.7, 'attack_type': 'xss'}
                else:
                    return {'threat_detected': False, 'confidence': 0.1, 'attack_type': 'none'}
        
        self.current_model = FallbackModel()
        self.model_version = "fallback_v1.0"
        self.model_accuracy = 0.65
    
    def setup_api_routes(self):
        """Konfiguriert API-Routen für Model-Updates."""
        
        @self.app.route('/api/model/info', methods=['GET'])
        def get_model_info():
            """Gibt aktuelle Modell-Informationen zurück."""
            return jsonify({
                "model_version": self.model_version,
                "accuracy": self.model_accuracy,
                "created_at": datetime.now().isoformat(),
                "detections_today": self.performance_stats["detections_today"],
                "uptime": self._calculate_uptime()
            })
        
        @self.app.route('/api/model/accuracy', methods=['GET'])
        def get_model_accuracy():
            """Gibt aktuelle Modell-Genauigkeit zurück."""
            return jsonify({
                "accuracy": self.model_accuracy,
                "model_version": self.model_version
            })
        
        @self.app.route('/api/model/update', methods=['POST'])
        def update_model():
            """Empfängt neues Modell vom Training-Server."""
            try:
                # Authentifizierung prüfen
                auth_header = request.headers.get('Authorization')
                if not self._verify_auth(auth_header):
                    return jsonify({"error": "Unauthorized"}), 401
                
                # Modell-Daten entschlüsseln
                encrypted_data = request.data
                if not self.cipher:
                    return jsonify({"error": "Encryption not configured"}), 500
                
                model_data = self.cipher.decrypt(encrypted_data)
                
                # Metadata aus Headers
                new_version = request.headers.get('X-Model-Version', 'unknown')
                new_accuracy = float(request.headers.get('X-Model-Accuracy', '0.0'))
                
                print(f"[LIVE-SERVER] 📥 Empfange Modell-Update: {new_version} (Genauigkeit: {new_accuracy:.3f})")
                
                # Backup des aktuellen Modells
                backup_success = self._backup_current_model()
                if not backup_success:
                    return jsonify({"error": "Backup failed"}), 500
                
                # Neues Modell installieren
                success = self._install_new_model(model_data, new_version, new_accuracy)
                
                if success:
                    self.performance_stats["model_updates"] += 1
                    return jsonify({
                        "success": True,
                        "message": f"Modell erfolgreich aktualisiert auf {new_version}",
                        "old_version": self.model_version,
                        "new_version": new_version,
                        "accuracy_improvement": new_accuracy - self.model_accuracy
                    })
                else:
                    return jsonify({"error": "Model installation failed"}), 500
                
            except Exception as e:
                print(f"[LIVE-SERVER] Update-Fehler: {e}")
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/model/backup', methods=['POST'])
        def backup_model():
            """Erstellt Backup des aktuellen Modells."""
            try:
                backup_path = self._backup_current_model()
                if backup_path:
                    return jsonify({
                        "success": True,
                        "backup_path": backup_path,
                        "model_version": self.model_version,
                        "model_hash": self._calculate_model_hash()
                    })
                else:
                    return jsonify({"error": "Backup failed"}), 500
                    
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/model/rollback', methods=['POST'])
        def rollback_model():
            """Führt Rollback zu vorherigem Modell durch."""
            try:
                data = request.get_json()
                backup_path = data.get('backup_path')
                model_version = data.get('model_version')
                
                success = self._perform_rollback(backup_path, model_version)
                
                if success:
                    return jsonify({
                        "success": True,
                        "message": f"Rollback zu {model_version} erfolgreich",
                        "current_version": self.model_version
                    })
                else:
                    return jsonify({"error": "Rollback failed"}), 500
                    
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/detect', methods=['POST'])
        def detect_attack():
            """Hauptendpoint für Angriffserkennung."""
            try:
                data = request.get_json()
                
                if not self.current_model:
                    return jsonify({"error": "No model loaded"}), 500
                
                # Führe Erkennung durch
                result = self.current_model.predict(data)
                
                # Dokumentiere Erkennung
                self._record_detection(data, result)
                
                return jsonify({
                    "threat_detected": result.get('threat_detected', False),
                    "confidence": result.get('confidence', 0.0),
                    "attack_type": result.get('attack_type', 'unknown'),
                    "model_version": self.model_version,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({"error": str(e)}), 500
    
    def _verify_auth(self, auth_header):
        """Verifiziert API-Authentifizierung."""
        if not auth_header or not auth_header.startswith('Bearer '):
            return False
        
        token = auth_header.split(' ')[1]
        expected_token = self.config.get('live_api_key', '')
        
        return token == expected_token
    
    def _backup_current_model(self):
        """Erstellt Backup des aktuellen Modells."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"backup_{self.model_version}_{timestamp}.pkl"
            backup_path = os.path.join(self.backups_path, backup_filename)
            
            if os.path.exists(self.current_model_path):
                shutil.copy2(self.current_model_path, backup_path)
                print(f"[LIVE-SERVER] 💾 Backup erstellt: {backup_filename}")
                return backup_path
            
            return None
            
        except Exception as e:
            print(f"[LIVE-SERVER] Backup-Fehler: {e}")
            return None
    
    def _install_new_model(self, model_data, new_version, new_accuracy):
        """Installiert neues KI-Modell."""
        try:
            # Validiere Modell-Daten
            try:
                new_model = pickle.loads(model_data)
                if not hasattr(new_model, 'predict'):
                    print("[LIVE-SERVER] ❌ Modell hat keine predict-Methode")
                    return False
            except Exception as e:
                print(f"[LIVE-SERVER] ❌ Ungültiges Modell-Format: {e}")
                return False
            
            # Speichere altes Modell für Rollback
            old_version = self.model_version
            old_accuracy = self.model_accuracy
            
            # Installiere neues Modell
            with open(self.current_model_path, 'wb') as f:
                f.write(model_data)
            
            # Aktualisiere Server-State
            self.current_model = new_model
            self.model_version = new_version
            self.model_accuracy = new_accuracy
            
            # Dokumentiere Update
            self._record_model_update(old_version, new_version, old_accuracy, new_accuracy)
            
            print(f"[LIVE-SERVER] ✅ Modell aktualisiert: {old_version} → {new_version}")
            print(f"[LIVE-SERVER] 📈 Genauigkeit: {old_accuracy:.3f} → {new_accuracy:.3f}")
            
            return True
            
        except Exception as e:
            print(f"[LIVE-SERVER] Installation-Fehler: {e}")
            return False
    
    def _perform_rollback(self, backup_path, target_version):
        """Führt Rollback zu Backup-Modell durch."""
        try:
            if not os.path.exists(backup_path):
                print(f"[LIVE-SERVER] ❌ Backup nicht gefunden: {backup_path}")
                return False
            
            # Lade Backup-Modell
            with open(backup_path, 'rb') as f:
                backup_model = pickle.load(f)
            
            # Installiere Backup als aktuelles Modell
            shutil.copy2(backup_path, self.current_model_path)
            
            # Aktualisiere Server-State
            old_version = self.model_version
            self.current_model = backup_model
            self.model_version = target_version
            self.model_accuracy = self._estimate_backup_accuracy(target_version)
            
            print(f"[LIVE-SERVER] 🔄 Rollback durchgeführt: {old_version} → {target_version}")
            
            # Dokumentiere Rollback
            self._record_rollback(old_version, target_version)
            
            return True
            
        except Exception as e:
            print(f"[LIVE-SERVER] Rollback-Fehler: {e}")
            return False
    
    def _estimate_backup_accuracy(self, version):
        """Schätzt Genauigkeit des Backup-Modells."""
        # Hole aus Datenbank wenn verfügbar
        conn = sqlite3.connect(self.live_db)
        cursor = conn.cursor()
        cursor.execute('SELECT accuracy FROM model_history WHERE model_version = ? ORDER BY update_timestamp DESC LIMIT 1', (version,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return result[0]
        else:
            return 0.7  # Fallback-Wert
    
    def _record_model_update(self, old_version, new_version, old_accuracy, new_accuracy):
        """Dokumentiert Modell-Update."""
        conn = sqlite3.connect(self.live_db)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO model_history 
            (model_version, accuracy, update_timestamp, update_source, performance_before, performance_after)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            new_version,
            new_accuracy,
            datetime.now().isoformat(),
            'training_server',
            old_accuracy,
            new_accuracy
        ))
        conn.commit()
        conn.close()
    
    def _record_rollback(self, old_version, target_version):
        """Dokumentiert Rollback."""
        conn = sqlite3.connect(self.live_db)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE model_history 
            SET rollback_performed = 1 
            WHERE model_version = ?
        ''', (old_version,))
        
        cursor.execute('''
            INSERT INTO model_history 
            (model_version, accuracy, update_timestamp, update_source, rollback_performed)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            target_version,
            self.model_accuracy,
            datetime.now().isoformat(),
            'rollback',
            True
        ))
        conn.commit()
        conn.close()
    
    def _record_detection(self, input_data, result):
        """Dokumentiert Angriffserkennung."""
        self.performance_stats["detections_today"] += 1
        
        if result.get('threat_detected'):
            self.performance_stats["true_positives"] += 1
        
        # Speichere in Datenbank
        conn = sqlite3.connect(self.live_db)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO live_detections 
            (timestamp, source_ip, attack_type, confidence, model_version, blocked)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            input_data.get('source_ip', 'unknown'),
            result.get('attack_type', 'unknown'),
            result.get('confidence', 0.0),
            self.model_version,
            result.get('threat_detected', False)
        ))
        conn.commit()
        conn.close()
    
    def _calculate_model_hash(self):
        """Berechnet Hash des aktuellen Modells."""
        if os.path.exists(self.current_model_path):
            with open(self.current_model_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        return ""
    
    def _calculate_uptime(self):
        """Berechnet Server-Uptime."""
        start_time = datetime.fromisoformat(self.performance_stats["uptime_start"])
        uptime = datetime.now() - start_time
        return str(uptime)
    
    def start_live_server(self):
        """Startet den Enhanced Live Server."""
        if self.running:
            return True, "Live Server läuft bereits"
        
        print("[LIVE-SERVER] Starte Enhanced Live Server...")
        self.running = True
        
        # Starte Flask-App in separatem Thread
        def run_flask():
            self.app.run(
                host=self.config.get('live_server_host', '0.0.0.0'),
                port=self.config.get('live_server_port', 5001),
                debug=False,
                threaded=True
            )
        
        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()
        
        print(f"[LIVE-SERVER] ✅ Server gestartet auf Port {self.config.get('live_server_port', 5001)}")
        print(f"[LIVE-SERVER] 🤖 Aktuelles Modell: {self.model_version} (Genauigkeit: {self.model_accuracy:.3f})")
        
        return True, "Enhanced Live Server erfolgreich gestartet"
    
    def get_server_status(self):
        """Gibt aktuellen Server-Status zurück."""
        return {
            "running": self.running,
            "model_version": self.model_version,
            "model_accuracy": self.model_accuracy,
            "performance_stats": self.performance_stats,
            "uptime": self._calculate_uptime(),
            "model_loaded": self.current_model is not None
        }
    
    def stop_live_server(self):
        """Stoppt den Live Server."""
        self.running = False
        return True, "Enhanced Live Server gestoppt"

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "live_server_host": "0.0.0.0",
        "live_server_port": 5001,
        "live_api_key": "secure_api_key_here"
    }
    
    live_server = EnhancedLiveServer(config)
    success, message = live_server.start_live_server()
    print(f"Live Server: {message}")
    
    # Lasse Server laufen
    try:
        while True:
            time.sleep(30)
            status = live_server.get_server_status()
            print(f"Status: Modell={status['model_version']}, Detections={status['performance_stats']['detections_today']}")
    except KeyboardInterrupt:
        live_server.stop_live_server()
        print("Live Server gestoppt")
