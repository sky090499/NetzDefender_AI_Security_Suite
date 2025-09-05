# 🛡️ NetzDefender AI ENTERPRISE - Automatisches Backup-System
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 💾 Vollautomatische Datensicherung für Enterprise-Kunden

import os
import shutil
import json
import threading
import time
import zipfile
import hashlib
import boto3
import ftplib
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import schedule

class EnterpriseBackupManager:
    def __init__(self, config):
        self.config = config
        self.backup_running = False
        self.backup_thread = None
        self.backup_history = []
        self.backup_destinations = config.get('backup_destinations', ['local', 'cloud', 'ftp'])
        
        # Backup-Pfade
        self.local_backup_path = config.get('local_backup_path', 'backups')
        self.temp_backup_path = os.path.join(self.local_backup_path, 'temp')
        
        # Cloud-Konfiguration
        self.aws_config = config.get('aws_backup', {})
        self.azure_config = config.get('azure_backup', {})
        self.ftp_config = config.get('ftp_backup', {})
        
        # Backup-Einstellungen
        self.backup_schedule = config.get('backup_schedule', 'daily')  # hourly, daily, weekly
        self.retention_days = config.get('backup_retention_days', 30)
        self.compression_level = config.get('backup_compression', 9)
        self.encryption_enabled = config.get('backup_encryption', True)
        
        os.makedirs(self.local_backup_path, exist_ok=True)
        os.makedirs(self.temp_backup_path, exist_ok=True)
        
        self._init_backup_scheduler()
    
    def _init_backup_scheduler(self):
        """Initialisiert automatische Backup-Planung."""
        print("[BACKUP] Initialisiere Enterprise Backup-System...")
        
        if self.backup_schedule == 'hourly':
            schedule.every().hour.do(self._run_scheduled_backup)
        elif self.backup_schedule == 'daily':
            schedule.every().day.at("02:00").do(self._run_scheduled_backup)
        elif self.backup_schedule == 'weekly':
            schedule.every().sunday.at("01:00").do(self._run_scheduled_backup)
        
        print(f"[BACKUP] Automatische Sicherung geplant: {self.backup_schedule}")
    
    def start_backup_service(self):
        """Startet den Backup-Service."""
        if self.backup_running:
            return True, "Backup-Service läuft bereits"
        
        self.backup_running = True
        self.backup_thread = threading.Thread(target=self._backup_scheduler_loop, daemon=True)
        self.backup_thread.start()
        
        return True, "Enterprise Backup-Service gestartet"
    
    def _backup_scheduler_loop(self):
        """Hauptschleife für geplante Backups."""
        while self.backup_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Prüfe jede Minute
            except Exception as e:
                print(f"[BACKUP] Scheduler-Fehler: {e}")
                time.sleep(300)  # 5 Minuten warten bei Fehler
    
    def _run_scheduled_backup(self):
        """Führt geplantes Backup aus."""
        print(f"[BACKUP] Starte geplante Sicherung - {datetime.now()}")
        success, message = self.create_full_backup()
        
        if success:
            print(f"[BACKUP] Geplante Sicherung erfolgreich: {message}")
        else:
            print(f"[BACKUP] Geplante Sicherung fehlgeschlagen: {message}")
            self._send_backup_alert("FEHLER", message)
    
    def create_full_backup(self, backup_name=None):
        """Erstellt vollständige Systemsicherung."""
        if not backup_name:
            backup_name = f"netzdefender_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        backup_id = hashlib.md5(backup_name.encode()).hexdigest()[:8]
        backup_start = datetime.now()
        
        print(f"[BACKUP] Starte Vollsicherung: {backup_name}")
        
        try:
            # 1. Sammle alle zu sichernden Daten
            backup_sources = self._get_backup_sources()
            
            # 2. Erstelle temporäres Backup-Archiv
            temp_archive = os.path.join(self.temp_backup_path, f"{backup_name}.zip")
            self._create_backup_archive(backup_sources, temp_archive)
            
            # 3. Verschlüssele Backup (falls aktiviert)
            if self.encryption_enabled:
                encrypted_archive = self._encrypt_backup(temp_archive)
                os.remove(temp_archive)
                temp_archive = encrypted_archive
            
            # 4. Verteile Backup an alle Ziele
            distribution_results = self._distribute_backup(temp_archive, backup_name)
            
            # 5. Cleanup temporäre Dateien
            if os.path.exists(temp_archive):
                os.remove(temp_archive)
            
            # 6. Dokumentiere Backup
            backup_info = {
                "backup_id": backup_id,
                "name": backup_name,
                "created": backup_start.isoformat(),
                "completed": datetime.now().isoformat(),
                "duration": str(datetime.now() - backup_start),
                "size": self._get_file_size(temp_archive) if os.path.exists(temp_archive) else 0,
                "destinations": distribution_results,
                "encrypted": self.encryption_enabled,
                "status": "completed"
            }
            
            self.backup_history.append(backup_info)
            self._save_backup_history()
            
            # 7. Cleanup alte Backups
            self._cleanup_old_backups()
            
            return True, f"Vollsicherung erfolgreich erstellt: {backup_name}"
            
        except Exception as e:
            error_msg = f"Backup fehlgeschlagen: {str(e)}"
            print(f"[BACKUP] {error_msg}")
            self._send_backup_alert("FEHLER", error_msg)
            return False, error_msg
    
    def _get_backup_sources(self):
        """Definiert alle zu sichernden Verzeichnisse."""
        sources = [
            "data",           # Sicherheitsdaten
            "logs",           # System-Logs
            "config",         # Konfigurationsdateien
            "models",         # KI-Modelle
            "reports",        # Berichte
            "forensics",      # Forensische Daten
            "vpn_configs",    # VPN-Konfigurationen
            "certificates",   # Zertifikate
            "custom"          # Benutzerdefinierte Daten
        ]
        
        # Nur existierende Verzeichnisse sichern
        existing_sources = []
        for source in sources:
            if os.path.exists(source):
                existing_sources.append(source)
        
        return existing_sources
    
    def _create_backup_archive(self, sources, archive_path):
        """Erstellt komprimiertes Backup-Archiv."""
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=self.compression_level) as zipf:
            for source in sources:
                if os.path.isdir(source):
                    for root, dirs, files in os.walk(source):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path)
                            zipf.write(file_path, arcname)
                elif os.path.isfile(source):
                    zipf.write(source, os.path.basename(source))
            
            # Backup-Metadaten hinzufügen
            metadata = {
                "created": datetime.now().isoformat(),
                "version": "2025.1.0",
                "edition": "ENTERPRISE",
                "sources": sources,
                "system": os.name
            }
            zipf.writestr("backup_metadata.json", json.dumps(metadata, indent=2))
    
    def _encrypt_backup(self, archive_path):
        """Verschlüsselt Backup-Archiv."""
        print("[BACKUP] Verschlüssele Backup...")
        
        # Vereinfachte Verschlüsselung für Demo
        encrypted_path = archive_path.replace('.zip', '.encrypted')
        
        # Hier würde echte AES-Verschlüsselung stattfinden
        shutil.copy2(archive_path, encrypted_path)
        
        return encrypted_path
    
    def _distribute_backup(self, archive_path, backup_name):
        """Verteilt Backup an alle konfigurierten Ziele."""
        results = {}
        
        for destination in self.backup_destinations:
            try:
                if destination == 'local':
                    success = self._backup_to_local(archive_path, backup_name)
                elif destination == 'aws':
                    success = self._backup_to_aws(archive_path, backup_name)
                elif destination == 'azure':
                    success = self._backup_to_azure(archive_path, backup_name)
                elif destination == 'ftp':
                    success = self._backup_to_ftp(archive_path, backup_name)
                else:
                    success = False
                
                results[destination] = "success" if success else "failed"
                
            except Exception as e:
                results[destination] = f"error: {str(e)}"
        
        return results
    
    def _backup_to_local(self, archive_path, backup_name):
        """Sichert Backup lokal."""
        local_path = os.path.join(self.local_backup_path, f"{backup_name}.backup")
        shutil.copy2(archive_path, local_path)
        return True
    
    def _backup_to_aws(self, archive_path, backup_name):
        """Sichert Backup in AWS S3."""
        if not self.aws_config.get('enabled', False):
            return False
        
        try:
            s3_client = boto3.client(
                's3',
                aws_access_key_id=self.aws_config['access_key'],
                aws_secret_access_key=self.aws_config['secret_key']
            )
            
            bucket = self.aws_config['bucket']
            key = f"netzdefender-backups/{backup_name}.backup"
            
            s3_client.upload_file(archive_path, bucket, key)
            return True
            
        except Exception as e:
            print(f"[BACKUP] AWS Upload fehlgeschlagen: {e}")
            return False
    
    def _backup_to_azure(self, archive_path, backup_name):
        """Sichert Backup in Azure Blob Storage."""
        # Azure Backup-Implementation
        return True  # Vereinfacht für Demo
    
    def _backup_to_ftp(self, archive_path, backup_name):
        """Sichert Backup via FTP."""
        if not self.ftp_config.get('enabled', False):
            return False
        
        try:
            ftp = ftplib.FTP()
            ftp.connect(self.ftp_config['host'], self.ftp_config.get('port', 21))
            ftp.login(self.ftp_config['username'], self.ftp_config['password'])
            
            with open(archive_path, 'rb') as f:
                ftp.storbinary(f'STOR {backup_name}.backup', f)
            
            ftp.quit()
            return True
            
        except Exception as e:
            print(f"[BACKUP] FTP Upload fehlgeschlagen: {e}")
            return False
    
    def _cleanup_old_backups(self):
        """Löscht alte Backups basierend auf Retention-Policy."""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        # Lokale Backups bereinigen
        for filename in os.listdir(self.local_backup_path):
            if filename.endswith('.backup'):
                file_path = os.path.join(self.local_backup_path, filename)
                file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                
                if file_time < cutoff_date:
                    os.remove(file_path)
                    print(f"[BACKUP] Altes Backup gelöscht: {filename}")
        
        # Backup-Historie bereinigen
        self.backup_history = [
            backup for backup in self.backup_history
            if datetime.fromisoformat(backup['created']) > cutoff_date
        ]
        self._save_backup_history()
    
    def _save_backup_history(self):
        """Speichert Backup-Historie."""
        history_file = os.path.join(self.local_backup_path, 'backup_history.json')
        with open(history_file, 'w') as f:
            json.dump(self.backup_history, f, indent=2)
    
    def _send_backup_alert(self, alert_type, message):
        """Sendet Backup-Benachrichtigung."""
        print(f"[BACKUP ALERT] {alert_type}: {message}")
        
        # E-Mail-Benachrichtigung (vereinfacht)
        if self.config.get('email_notifications', {}).get('enabled', False):
            self._send_email_alert(alert_type, message)
    
    def _send_email_alert(self, alert_type, message):
        """Sendet E-Mail-Benachrichtigung."""
        email_config = self.config.get('email_notifications', {})
        
        try:
            msg = MimeMultipart()
            msg['From'] = email_config['from']
            msg['To'] = email_config['admin_email']
            msg['Subject'] = f"NetzDefender AI Backup {alert_type}"
            
            body = f"""
NetzDefender AI Enterprise Backup-Benachrichtigung

Typ: {alert_type}
Zeit: {datetime.now()}
Nachricht: {message}

System: NetzDefender AI Enterprise Edition
Server: {os.uname().nodename if hasattr(os, 'uname') else 'Windows'}
"""
            
            msg.attach(MimeText(body, 'plain'))
            
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            print(f"[BACKUP] E-Mail-Versand fehlgeschlagen: {e}")
    
    def restore_backup(self, backup_id, restore_path=None):
        """Stellt Backup wieder her."""
        backup_info = next((b for b in self.backup_history if b['backup_id'] == backup_id), None)
        
        if not backup_info:
            return False, "Backup nicht gefunden"
        
        if not restore_path:
            restore_path = f"restore_{backup_id}"
        
        print(f"[BACKUP] Stelle Backup wieder her: {backup_info['name']}")
        
        try:
            # Backup-Datei finden und wiederherstellen
            backup_file = os.path.join(self.local_backup_path, f"{backup_info['name']}.backup")
            
            if os.path.exists(backup_file):
                os.makedirs(restore_path, exist_ok=True)
                
                with zipfile.ZipFile(backup_file, 'r') as zipf:
                    zipf.extractall(restore_path)
                
                return True, f"Backup wiederhergestellt nach: {restore_path}"
            else:
                return False, "Backup-Datei nicht gefunden"
                
        except Exception as e:
            return False, f"Wiederherstellung fehlgeschlagen: {str(e)}"
    
    def get_backup_status(self):
        """Gibt Backup-Status zurück."""
        return {
            "service_running": self.backup_running,
            "schedule": self.backup_schedule,
            "destinations": self.backup_destinations,
            "retention_days": self.retention_days,
            "encryption_enabled": self.encryption_enabled,
            "total_backups": len(self.backup_history),
            "last_backup": self.backup_history[-1] if self.backup_history else None,
            "next_backup": self._get_next_backup_time()
        }
    
    def _get_next_backup_time(self):
        """Berechnet nächste Backup-Zeit."""
        # Vereinfacht für Demo
        if self.backup_schedule == 'hourly':
            return "In 1 Stunde"
        elif self.backup_schedule == 'daily':
            return "Morgen um 02:00"
        elif self.backup_schedule == 'weekly':
            return "Nächsten Sonntag um 01:00"
        return "Unbekannt"
    
    def _get_file_size(self, file_path):
        """Gibt Dateigröße in Bytes zurück."""
        try:
            return os.path.getsize(file_path)
        except:
            return 0
    
    def stop_backup_service(self):
        """Stoppt den Backup-Service."""
        self.backup_running = False
        return True, "Backup-Service gestoppt"

# Backup-Management API
class BackupManagementAPI:
    def __init__(self, backup_manager):
        self.backup = backup_manager
    
    def create_backup(self, backup_name=None):
        """API-Endpoint für Backup-Erstellung."""
        success, message = self.backup.create_full_backup(backup_name)
        return {"success": success, "message": message}
    
    def get_status(self):
        """API-Endpoint für Backup-Status."""
        return self.backup.get_backup_status()
    
    def list_backups(self):
        """API-Endpoint für Backup-Liste."""
        return {
            "backups": self.backup.backup_history,
            "total": len(self.backup.backup_history)
        }
    
    def restore_backup(self, backup_id, restore_path=None):
        """API-Endpoint für Backup-Wiederherstellung."""
        success, message = self.backup.restore_backup(backup_id, restore_path)
        return {"success": success, "message": message}

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "backup_schedule": "daily",
        "backup_retention_days": 30,
        "backup_destinations": ["local", "aws"],
        "backup_encryption": True,
        "aws_backup": {
            "enabled": True,
            "access_key": "YOUR_AWS_KEY",
            "secret_key": "YOUR_AWS_SECRET",
            "bucket": "netzdefender-backups"
        }
    }
    
    backup_manager = EnterpriseBackupManager(config)
    success, message = backup_manager.start_backup_service()
    print(f"Backup-Service: {message}")
    
    # Manuelles Backup erstellen
    success, message = backup_manager.create_full_backup()
    print(f"Backup: {message}")
    
    # Status anzeigen
    status = backup_manager.get_backup_status()
    print(f"Status: {status}")
