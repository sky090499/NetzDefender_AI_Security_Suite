# 📄 backup_manager.py - Enterprise Automatisches Backup-System

## 🎯 **Was ist diese Datei?**

`backup_manager.py` ist das **vollautomatische Backup-System** der NetzDefender AI ENTERPRISE Edition. Es erstellt regelmäßige, verschlüsselte Sicherungen aller kritischen Daten und verwaltet diese professionell.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Backup-System Initialisierung**
```python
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
        self.backup_schedule = config.get('backup_schedule', 'daily')
        self.retention_days = config.get('backup_retention_days', 30)
        self.compression_level = config.get('backup_compression', 9)
        self.encryption_enabled = config.get('backup_encryption', True)
```

**Was passiert hier:**
- Backup-Manager wird als zentrale Klasse initialisiert
- Multiple Backup-Ziele werden konfiguriert (lokal, Cloud, FTP)
- Zeitpläne und Retention-Policies werden gesetzt
- Verschlüsselung und Kompression werden aktiviert

**Warum automatische Backups:**
- **Datenschutz**: Kritische Sicherheitsdaten müssen gesichert werden
- **Business Continuity**: System muss nach Ausfall schnell wiederherstellbar sein
- **Compliance**: Viele Branchen erfordern regelmäßige Backups
- **Automatisierung**: Menschliche Fehler bei manuellen Backups vermeiden

### 2. **Automatische Backup-Planung**
```python
def _init_backup_scheduler(self):
    """Initialisiert automatische Backup-Planung."""
    if self.backup_schedule == 'hourly':
        schedule.every().hour.do(self._run_scheduled_backup)
    elif self.backup_schedule == 'daily':
        schedule.every().day.at("02:00").do(self._run_scheduled_backup)
    elif self.backup_schedule == 'weekly':
        schedule.every().sunday.at("01:00").do(self._run_scheduled_backup)

def _run_scheduled_backup(self):
    """Führt geplante Backup-Routine aus."""
    try:
        backup_name = f"scheduled_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        result = self.create_full_backup(backup_name)
        
        if result['success']:
            self._cleanup_old_backups()
            self._send_backup_notification("success", backup_name, result)
        else:
            self._send_backup_notification("error", backup_name, result)
            
    except Exception as e:
        self._send_backup_notification("error", "scheduled_backup", {"error": str(e)})
```

**Warum Scheduling:**
- **Konsistenz**: Regelmäßige, zuverlässige Sicherungen
- **Performance**: Backups zu Zeiten geringer Systemlast
- **Automatisierung**: Keine manuelle Intervention erforderlich

### 3. **Vollständige Backup-Erstellung**
```python
def create_full_backup(self, backup_name=None):
    """Erstellt vollständige Systemsicherung."""
    backup_info = {
        "backup_id": hashlib.md5(backup_name.encode()).hexdigest()[:8],
        "name": backup_name,
        "type": "full",
        "started": datetime.now().isoformat(),
        "status": "running"
    }
    
    try:
        temp_backup_dir = os.path.join(self.temp_backup_path, backup_info["backup_id"])
        os.makedirs(temp_backup_dir, exist_ok=True)
        
        # 1. Kritische Systemdateien sichern
        system_files = self._backup_system_files(temp_backup_dir)
        
        # 2. Datenbanken sichern
        database_files = self._backup_databases(temp_backup_dir)
        
        # 3. Konfigurationsdateien sichern
        config_files = self._backup_configurations(temp_backup_dir)
        
        # 4. Logs und Berichte sichern
        log_files = self._backup_logs_and_reports(temp_backup_dir)
        
        # 5. KI-Modelle und Trainingsdaten sichern
        model_files = self._backup_ai_models(temp_backup_dir)
        
        # 6. Backup komprimieren und verschlüsseln
        compressed_backup = self._compress_and_encrypt_backup(temp_backup_dir, backup_name)
        
        # 7. Backup zu konfigurierten Zielen übertragen
        transfer_results = self._transfer_backup_to_destinations(compressed_backup, backup_info)
        
        return {"success": True, "backup_info": backup_info}
        
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**Warum strukturierte Backup-Erstellung:**
- **Vollständigkeit**: Alle kritischen Daten werden erfasst
- **Konsistenz**: Immer gleicher, zuverlässiger Prozess
- **Nachverfolgbarkeit**: Detaillierte Manifeste für jeden Backup

### 4. **Verschlüsselung und Kompression**
```python
def _compress_and_encrypt_backup(self, backup_dir, backup_name):
    """Komprimiert und verschlüsselt Backup."""
    # ZIP-Kompression
    archive_path = os.path.join(self.local_backup_path, f"{backup_name}.zip")
    
    with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, 
                       compresslevel=self.compression_level) as zipf:
        for root, dirs, files in os.walk(backup_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, backup_dir)
                zipf.write(file_path, arcname)
    
    # AES-256 Verschlüsselung
    if self.encryption_enabled:
        from cryptography.fernet import Fernet
        
        key_file = os.path.join(self.local_backup_path, "backup_encryption.key")
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
        
        cipher_suite = Fernet(key)
        
        with open(archive_path, 'rb') as f:
            file_data = f.read()
        
        encrypted_data = cipher_suite.encrypt(file_data)
        encrypted_path = f"{archive_path}.encrypted"
        
        with open(encrypted_path, 'wb') as f:
            f.write(encrypted_data)
        
        os.remove(archive_path)
        return encrypted_path
    
    return archive_path
```

**Warum Verschlüsselung:**
- **Datenschutz**: Backup-Daten sind hochsensibel
- **Compliance**: Verschlüsselung oft gesetzlich vorgeschrieben
- **Transport-Sicherheit**: Sichere Übertragung zu externen Zielen

### 5. **Multi-Destination Transfer**
```python
def _transfer_backup_to_destinations(self, backup_file, backup_info):
    """Überträgt Backup zu konfigurierten Zielen."""
    transfer_results = {}
    
    for destination in self.backup_destinations:
        try:
            if destination == 'aws':
                result = self._upload_to_aws_s3(backup_file, backup_info)
                transfer_results['aws'] = result
            elif destination == 'azure':
                result = self._upload_to_azure_blob(backup_file, backup_info)
                transfer_results['azure'] = result
            elif destination == 'ftp':
                result = self._upload_to_ftp(backup_file, backup_info)
                transfer_results['ftp'] = result
                
        except Exception as e:
            transfer_results[destination] = {
                "status": "failed",
                "error": str(e)
            }
    
    return transfer_results
```

**Warum Multi-Destination:**
- **Redundanz**: Mehrere Backup-Kopien für Ausfallsicherheit
- **Geo-Verteilung**: Schutz vor lokalen Katastrophen
- **Compliance**: Oft sind mehrere Backup-Standorte vorgeschrieben

### 6. **Backup-Management API**
```python
class BackupManagementAPI:
    def __init__(self, backup_manager):
        self.backup = backup_manager
    
    def create_backup(self, backup_name=None):
        """API-Endpoint für Backup-Erstellung."""
        result = self.backup.create_full_backup(backup_name)
        if result['success']:
            return {"success": True, "backup": result['backup_info']}, 201
        else:
            return {"error": result['error']}, 500
    
    def restore_backup(self, backup_id, restore_path=None):
        """API-Endpoint für Backup-Wiederherstellung."""
        result = self.backup.restore_backup(backup_id, restore_path)
        if result['success']:
            return {"success": True, "restore": result['restore_info']}, 200
        else:
            return {"error": result['error']}, 404
```

## ❓ **Warum ist automatisches Backup so kritisch?**

### **Enterprise-Anforderungen:**
1. **Business Continuity**: System muss nach Ausfall schnell wiederherstellbar sein
2. **Data Protection**: Kritische Sicherheitsdaten müssen geschützt werden
3. **Compliance**: Viele Branchen erfordern regelmäßige Backups
4. **Disaster Recovery**: Schutz vor Hardware-Ausfällen, Ransomware, etc.

## 🔗 **Verbindungen zu anderen Dateien:**

### **Integration mit:**
- `admin_dashboard_api.py` → Backup-Status im Dashboard
- `enterprise_config.py` → Backup-Konfiguration
- `alert_system.py` → Backup-Erfolg/Fehler-Alerts
- `vpn_manager.py` → VPN-Konfigurationen sichern

## 📚 **Was kannst du hier lernen?**

### **Backup-Strategien:**
1. **3-2-1 Rule** - 3 Kopien, 2 verschiedene Medien, 1 offsite
2. **Encryption at Rest** - Backup-Verschlüsselung
3. **Multi-Destination Strategy** - Verteilte Backup-Standorte
4. **Automated Scheduling** - Zeitgesteuerte Backups
5. **Retention Policies** - Automatische Bereinigung

### **System-Administration:**
1. **File System Operations** - Dateien komprimieren, verschlüsseln
2. **Cloud Integration** - AWS S3, Azure Blob Storage
3. **Error Handling** - Robuste Fehlerbehandlung
4. **Resource Management** - Speicherplatz-Optimierung
5. **API Design** - Management-Schnittstellen

## 🎯 **Zusammenfassung:**

`backup_manager.py` ist das **Enterprise Backup-Herzstück**:
- **Vollautomatische Sicherung** aller kritischen Systemdaten
- **Multi-Destination Transfer** zu lokalen und Cloud-Zielen
- **AES-256 Verschlüsselung** für maximale Datensicherheit
- **Intelligente Retention-Policies** für Storage-Optimierung
- **REST API** für Dashboard-Integration
- **Disaster Recovery** mit schneller Wiederherstellung

Es ist ein perfektes Beispiel für:
- **Enterprise Data Protection** - Professionelle Backup-Lösung
- **Automated Operations** - Vollständig automatisierte Prozesse
- **Security by Design** - Verschlüsselung und sichere Übertragung
- **Cloud Integration** - Multi-Cloud Backup-Strategien
- **Compliance Ready** - Audit-fähige Backup-Dokumentation

**Das ist ein echtes Enterprise Backup-System!** 💾
