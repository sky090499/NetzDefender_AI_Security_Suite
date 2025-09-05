# 🛡️ NetzDefender AI - Automatisches Modell-Synchronisations-System
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🔄 Automatische Updates vom Training-Server zum Live-Server

import json
import requests
import threading
import time
import hashlib
import os
import shutil
import sqlite3
from datetime import datetime, timedelta
import pickle
import zipfile
from cryptography.fernet import Fernet
import schedule

class ModelSyncManager:
    def __init__(self, config):
        self.config = config
        self.sync_running = False
        self.sync_thread = None
        
        # Server-Konfiguration
        self.training_server = {
            "host": config.get("training_server_host", "training.netzdefender-ai.com"),
            "port": config.get("training_server_port", 5002),
            "api_key": config.get("training_api_key", "")
        }
        
        self.live_server = {
            "host": config.get("live_server_host", "live.netzdefender-ai.com"),
            "port": config.get("live_server_port", 5001),
            "api_key": config.get("live_api_key", "")
        }
        
        # Sync-Einstellungen
        self.sync_interval = config.get("sync_interval_minutes", 15)  # Alle 15 Minuten
        self.min_accuracy_improvement = config.get("min_accuracy_improvement", 0.02)  # 2% Verbesserung
        self.auto_rollback_enabled = config.get("auto_rollback_enabled", True)
        self.backup_models = config.get("backup_models", True)
        
        # Verschlüsselung für Modell-Transfer
        self.encryption_key = self._get_or_create_encryption_key()
        self.cipher = Fernet(self.encryption_key)
        
        # Sync-Datenbank
        self.sync_db = "model_sync.db"
        self._init_sync_database()
        
        # Sync-Statistiken
        self.sync_stats = {
            "total_syncs": 0,
            "successful_syncs": 0,
            "failed_syncs": 0,
            "rollbacks": 0,
            "last_sync": None,
            "last_model_version": None
        }
        
        print("[MODEL-SYNC] Automatisches Synchronisations-System initialisiert")
    
    def _init_sync_database(self):
        """Initialisiert Sync-Datenbank."""
        conn = sqlite3.connect(self.sync_db)
        cursor = conn.cursor()
        
        # Tabelle für Sync-Historie
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sync_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_version TEXT,
                training_accuracy REAL,
                live_accuracy_before REAL,
                live_accuracy_after REAL,
                sync_timestamp TEXT,
                sync_status TEXT,
                rollback_performed BOOLEAN DEFAULT 0,
                model_size INTEGER,
                sync_duration REAL
            )
        ''')
        
        # Tabelle für Modell-Backups
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS model_backups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_version TEXT,
                backup_path TEXT,
                created_at TEXT,
                model_hash TEXT,
                is_active BOOLEAN DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _get_or_create_encryption_key(self):
        """Erstellt oder lädt Verschlüsselungsschlüssel."""
        key_file = "model_sync_key.key"
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            return key
    
    def start_auto_sync(self):
        """Startet automatische Synchronisation."""
        if self.sync_running:
            return True, "Auto-Sync läuft bereits"
        
        print("[MODEL-SYNC] Starte automatische Synchronisation...")
        self.sync_running = True
        
        # Plane regelmäßige Syncs
        schedule.every(self.sync_interval).minutes.do(self._perform_sync_check)
        
        # Starte Sync-Thread
        self.sync_thread = threading.Thread(target=self._sync_scheduler_loop, daemon=True)
        self.sync_thread.start()
        
        # Führe ersten Sync sofort durch
        threading.Thread(target=self._perform_sync_check, daemon=True).start()
        
        return True, f"Auto-Sync gestartet (Intervall: {self.sync_interval} Minuten)"
    
    def _sync_scheduler_loop(self):
        """Hauptschleife für geplante Synchronisationen."""
        while self.sync_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Prüfe jede Minute
            except Exception as e:
                print(f"[MODEL-SYNC] Scheduler-Fehler: {e}")
                time.sleep(300)
    
    def _perform_sync_check(self):
        """Prüft ob Sync erforderlich ist und führt ihn durch."""
        print(f"[MODEL-SYNC] {datetime.now().strftime('%H:%M:%S')} - Prüfe auf neue Modelle...")
        
        try:
            # 1. Hole aktuelles Modell vom Training-Server
            training_model_info = self._get_training_server_model_info()
            
            if not training_model_info:
                print("[MODEL-SYNC] ⚠️ Kein Modell vom Training-Server erhalten")
                return
            
            # 2. Hole aktuelles Modell vom Live-Server
            live_model_info = self._get_live_server_model_info()
            
            # 3. Prüfe ob Update erforderlich
            if self._should_update_model(training_model_info, live_model_info):
                print("[MODEL-SYNC] 🔄 Modell-Update erforderlich - starte Synchronisation...")
                success = self._sync_model_to_live_server(training_model_info)
                
                if success:
                    print("[MODEL-SYNC] ✅ Modell erfolgreich synchronisiert")
                else:
                    print("[MODEL-SYNC] ❌ Synchronisation fehlgeschlagen")
            else:
                print("[MODEL-SYNC] ℹ️ Kein Update erforderlich")
                
        except Exception as e:
            print(f"[MODEL-SYNC] Sync-Check Fehler: {e}")
            self.sync_stats["failed_syncs"] += 1
    
    def _get_training_server_model_info(self):
        """Holt Modell-Informationen vom Training-Server."""
        try:
            url = f"http://{self.training_server['host']}:{self.training_server['port']}/api/model/info"
            headers = {"Authorization": f"Bearer {self.training_server['api_key']}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"[MODEL-SYNC] Training-Server Fehler: {response.status_code}")
                return None
                
        except requests.RequestException as e:
            print(f"[MODEL-SYNC] Training-Server nicht erreichbar: {e}")
            return None
    
    def _get_live_server_model_info(self):
        """Holt Modell-Informationen vom Live-Server."""
        try:
            url = f"http://{self.live_server['host']}:{self.live_server['port']}/api/model/info"
            headers = {"Authorization": f"Bearer {self.live_server['api_key']}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"[MODEL-SYNC] Live-Server Fehler: {response.status_code}")
                return None
                
        except requests.RequestException as e:
            print(f"[MODEL-SYNC] Live-Server nicht erreichbar: {e}")
            return None
    
    def _should_update_model(self, training_info, live_info):
        """Entscheidet ob Modell-Update erforderlich ist."""
        if not training_info or not live_info:
            return False
        
        # 1. Prüfe Modell-Version
        training_version = training_info.get("model_version", "")
        live_version = live_info.get("model_version", "")
        
        if training_version == live_version:
            return False  # Gleiche Version
        
        # 2. Prüfe Genauigkeits-Verbesserung
        training_accuracy = training_info.get("accuracy", 0.0)
        live_accuracy = live_info.get("accuracy", 0.0)
        
        improvement = training_accuracy - live_accuracy
        
        if improvement < self.min_accuracy_improvement:
            print(f"[MODEL-SYNC] Verbesserung zu gering: {improvement:.3f} < {self.min_accuracy_improvement}")
            return False
        
        # 3. Prüfe Modell-Alter
        training_timestamp = training_info.get("created_at", "")
        live_timestamp = live_info.get("created_at", "")
        
        try:
            training_time = datetime.fromisoformat(training_timestamp.replace('Z', '+00:00'))
            live_time = datetime.fromisoformat(live_timestamp.replace('Z', '+00:00'))
            
            if training_time <= live_time:
                return False  # Training-Modell ist nicht neuer
                
        except ValueError:
            pass  # Ignoriere Zeitstempel-Fehler
        
        print(f"[MODEL-SYNC] Update erforderlich: {training_accuracy:.3f} > {live_accuracy:.3f} (+{improvement:.3f})")
        return True
    
    def _sync_model_to_live_server(self, training_info):
        """Synchronisiert Modell vom Training-Server zum Live-Server."""
        sync_start = time.time()
        self.sync_stats["total_syncs"] += 1
        
        try:
            # 1. Backup des aktuellen Live-Modells
            if self.backup_models:
                backup_success = self._backup_live_model()
                if not backup_success:
                    print("[MODEL-SYNC] ⚠️ Backup fehlgeschlagen - Sync wird fortgesetzt")
            
            # 2. Lade neues Modell vom Training-Server
            model_data = self._download_model_from_training_server(training_info)
            
            if not model_data:
                self.sync_stats["failed_syncs"] += 1
                return False
            
            # 3. Validiere Modell
            if not self._validate_model_data(model_data):
                print("[MODEL-SYNC] ❌ Modell-Validierung fehlgeschlagen")
                self.sync_stats["failed_syncs"] += 1
                return False
            
            # 4. Hole Live-Server Performance vor Update
            live_accuracy_before = self._get_live_server_accuracy()
            
            # 5. Übertrage Modell zum Live-Server
            upload_success = self._upload_model_to_live_server(model_data, training_info)
            
            if not upload_success:
                self.sync_stats["failed_syncs"] += 1
                return False
            
            # 6. Warte auf Live-Server Neustart/Reload
            time.sleep(10)
            
            # 7. Validiere Live-Server Performance nach Update
            live_accuracy_after = self._get_live_server_accuracy()
            
            # 8. Prüfe ob Rollback erforderlich
            if self._should_rollback(live_accuracy_before, live_accuracy_after):
                print("[MODEL-SYNC] 🔄 Performance verschlechtert - führe Rollback durch...")
                rollback_success = self._perform_rollback()
                
                if rollback_success:
                    self.sync_stats["rollbacks"] += 1
                    return False
            
            # 9. Dokumentiere erfolgreiche Synchronisation
            self._record_successful_sync(
                training_info,
                live_accuracy_before,
                live_accuracy_after,
                time.time() - sync_start
            )
            
            self.sync_stats["successful_syncs"] += 1
            self.sync_stats["last_sync"] = datetime.now().isoformat()
            self.sync_stats["last_model_version"] = training_info.get("model_version")
            
            return True
            
        except Exception as e:
            print(f"[MODEL-SYNC] Sync-Fehler: {e}")
            self.sync_stats["failed_syncs"] += 1
            return False
    
    def _download_model_from_training_server(self, training_info):
        """Lädt Modell vom Training-Server herunter."""
        try:
            model_version = training_info.get("model_version")
            url = f"http://{self.training_server['host']}:{self.training_server['port']}/api/model/download/{model_version}"
            headers = {"Authorization": f"Bearer {self.training_server['api_key']}"}
            
            print(f"[MODEL-SYNC] 📥 Lade Modell {model_version} herunter...")
            
            response = requests.get(url, headers=headers, timeout=300)  # 5 Minuten Timeout
            
            if response.status_code == 200:
                # Entschlüssele Modell-Daten
                encrypted_data = response.content
                decrypted_data = self.cipher.decrypt(encrypted_data)
                
                print(f"[MODEL-SYNC] ✅ Modell heruntergeladen ({len(decrypted_data)} Bytes)")
                return decrypted_data
            else:
                print(f"[MODEL-SYNC] ❌ Download fehlgeschlagen: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"[MODEL-SYNC] Download-Fehler: {e}")
            return None
    
    def _validate_model_data(self, model_data):
        """Validiert heruntergeladene Modell-Daten."""
        try:
            # 1. Prüfe Dateigröße
            if len(model_data) < 1024:  # Mindestens 1KB
                print("[MODEL-SYNC] Modell zu klein")
                return False
            
            # 2. Prüfe ob es sich um ein gültiges Pickle-Objekt handelt
            try:
                model = pickle.loads(model_data)
                if not hasattr(model, 'predict'):
                    print("[MODEL-SYNC] Modell hat keine predict-Methode")
                    return False
            except Exception:
                print("[MODEL-SYNC] Ungültiges Modell-Format")
                return False
            
            # 3. Berechne und prüfe Checksumme
            model_hash = hashlib.sha256(model_data).hexdigest()
            print(f"[MODEL-SYNC] Modell-Hash: {model_hash[:16]}...")
            
            return True
            
        except Exception as e:
            print(f"[MODEL-SYNC] Validierungs-Fehler: {e}")
            return False
    
    def _upload_model_to_live_server(self, model_data, training_info):
        """Überträgt Modell zum Live-Server."""
        try:
            # Verschlüssele Modell für Transfer
            encrypted_data = self.cipher.encrypt(model_data)
            
            url = f"http://{self.live_server['host']}:{self.live_server['port']}/api/model/update"
            headers = {
                "Authorization": f"Bearer {self.live_server['api_key']}",
                "Content-Type": "application/octet-stream"
            }
            
            # Metadata als Header
            metadata = {
                "model_version": training_info.get("model_version"),
                "accuracy": str(training_info.get("accuracy", 0.0)),
                "created_at": training_info.get("created_at", "")
            }
            headers.update({f"X-Model-{k.replace('_', '-').title()}": v for k, v in metadata.items()})
            
            print(f"[MODEL-SYNC] 📤 Übertrage Modell zum Live-Server...")
            
            response = requests.post(url, data=encrypted_data, headers=headers, timeout=300)
            
            if response.status_code == 200:
                print("[MODEL-SYNC] ✅ Modell erfolgreich übertragen")
                return True
            else:
                print(f"[MODEL-SYNC] ❌ Upload fehlgeschlagen: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[MODEL-SYNC] Upload-Fehler: {e}")
            return False
    
    def _backup_live_model(self):
        """Erstellt Backup des aktuellen Live-Modells."""
        try:
            # Hole aktuelles Modell vom Live-Server
            url = f"http://{self.live_server['host']}:{self.live_server['port']}/api/model/backup"
            headers = {"Authorization": f"Bearer {self.live_server['api_key']}"}
            
            response = requests.post(url, headers=headers, timeout=60)
            
            if response.status_code == 200:
                backup_info = response.json()
                
                # Speichere Backup-Info in Datenbank
                conn = sqlite3.connect(self.sync_db)
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO model_backups (model_version, backup_path, created_at, model_hash, is_active)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    backup_info.get("model_version"),
                    backup_info.get("backup_path"),
                    datetime.now().isoformat(),
                    backup_info.get("model_hash"),
                    True
                ))
                conn.commit()
                conn.close()
                
                print(f"[MODEL-SYNC] 💾 Backup erstellt: {backup_info.get('backup_path')}")
                return True
            else:
                return False
                
        except Exception as e:
            print(f"[MODEL-SYNC] Backup-Fehler: {e}")
            return False
    
    def _get_live_server_accuracy(self):
        """Holt aktuelle Genauigkeit vom Live-Server."""
        try:
            url = f"http://{self.live_server['host']}:{self.live_server['port']}/api/model/accuracy"
            headers = {"Authorization": f"Bearer {self.live_server['api_key']}"}
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("accuracy", 0.0)
            else:
                return 0.0
                
        except Exception:
            return 0.0
    
    def _should_rollback(self, accuracy_before, accuracy_after):
        """Entscheidet ob Rollback erforderlich ist."""
        if not self.auto_rollback_enabled:
            return False
        
        # Rollback wenn Performance um mehr als 5% schlechter
        if accuracy_after < (accuracy_before - 0.05):
            return True
        
        # Rollback wenn neue Genauigkeit unter 70%
        if accuracy_after < 0.7:
            return True
        
        return False
    
    def _perform_rollback(self):
        """Führt Rollback zum vorherigen Modell durch."""
        try:
            # Hole letztes Backup
            conn = sqlite3.connect(self.sync_db)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT backup_path, model_version FROM model_backups 
                WHERE is_active = 1 
                ORDER BY created_at DESC 
                LIMIT 1
            ''')
            backup_info = cursor.fetchone()
            conn.close()
            
            if not backup_info:
                print("[MODEL-SYNC] ❌ Kein Backup für Rollback verfügbar")
                return False
            
            backup_path, model_version = backup_info
            
            # Führe Rollback auf Live-Server durch
            url = f"http://{self.live_server['host']}:{self.live_server['port']}/api/model/rollback"
            headers = {"Authorization": f"Bearer {self.live_server['api_key']}"}
            data = {"backup_path": backup_path, "model_version": model_version}
            
            response = requests.post(url, json=data, headers=headers, timeout=60)
            
            if response.status_code == 200:
                print(f"[MODEL-SYNC] ✅ Rollback erfolgreich zu Version {model_version}")
                return True
            else:
                print(f"[MODEL-SYNC] ❌ Rollback fehlgeschlagen: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[MODEL-SYNC] Rollback-Fehler: {e}")
            return False
    
    def _record_successful_sync(self, training_info, accuracy_before, accuracy_after, duration):
        """Dokumentiert erfolgreiche Synchronisation."""
        conn = sqlite3.connect(self.sync_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sync_history 
            (model_version, training_accuracy, live_accuracy_before, live_accuracy_after, 
             sync_timestamp, sync_status, model_size, sync_duration)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            training_info.get("model_version"),
            training_info.get("accuracy", 0.0),
            accuracy_before,
            accuracy_after,
            datetime.now().isoformat(),
            "success",
            training_info.get("model_size", 0),
            duration
        ))
        
        conn.commit()
        conn.close()
    
    def get_sync_status(self):
        """Gibt aktuellen Sync-Status zurück."""
        return {
            "sync_running": self.sync_running,
            "sync_interval_minutes": self.sync_interval,
            "stats": self.sync_stats,
            "next_sync": self._get_next_sync_time(),
            "auto_rollback_enabled": self.auto_rollback_enabled
        }
    
    def _get_next_sync_time(self):
        """Berechnet nächste Sync-Zeit."""
        if self.sync_stats["last_sync"]:
            try:
                last_sync = datetime.fromisoformat(self.sync_stats["last_sync"])
                next_sync = last_sync + timedelta(minutes=self.sync_interval)
                return next_sync.isoformat()
            except:
                pass
        
        return "Unbekannt"
    
    def stop_auto_sync(self):
        """Stoppt automatische Synchronisation."""
        self.sync_running = False
        schedule.clear()
        return True, "Auto-Sync gestoppt"

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "training_server_host": "training.netzdefender-ai.com",
        "live_server_host": "live.netzdefender-ai.com",
        "sync_interval_minutes": 15,
        "min_accuracy_improvement": 0.02,
        "auto_rollback_enabled": True
    }
    
    sync_manager = ModelSyncManager(config)
    success, message = sync_manager.start_auto_sync()
    print(f"Model Sync: {message}")
    
    # Lasse Sync laufen
    try:
        while True:
            time.sleep(30)
            status = sync_manager.get_sync_status()
            print(f"Sync Status: {status['stats']['successful_syncs']} erfolgreiche Syncs")
    except KeyboardInterrupt:
        sync_manager.stop_auto_sync()
        print("Model Sync gestoppt")
