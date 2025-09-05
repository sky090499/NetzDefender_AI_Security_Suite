# 📄 model_sync_manager.py - Automatisches KI-Modell Synchronisations-System

## 🎯 **Was ist diese Datei?**

`model_sync_manager.py` ist das **intelligente Synchronisations-Herzstück** des Multi-Server AI-Systems. Es überträgt automatisch verbesserte KI-Modelle vom Training-Server zum Live-Server und sorgt für kontinuierliche Verbesserung der Angriffserkennung.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Sync-Manager Initialisierung**
```python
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
```

**Was passiert hier:**
- Verbindung zu Training- und Live-Server wird konfiguriert
- Sync-Intervall und Qualitätsschwellen werden gesetzt
- Automatisches Rollback und Backup werden aktiviert
- Verschlüsselung für sichere Modell-Übertragung

**Warum automatische Modell-Synchronisation:**
- **Kontinuierliche Verbesserung**: Neue Angriffsmuster werden sofort erkannt
- **Zero-Downtime Updates**: Live-System läuft während Updates weiter
- **Qualitätssicherung**: Nur bessere Modelle werden übertragen
- **Automatisierung**: Keine manuelle Intervention erforderlich

### 2. **Intelligente Sync-Logik**
```python
def _should_sync_model(self, training_model_info, live_model_info):
    """Entscheidet ob Modell synchronisiert werden soll."""
    try:
        # Aktuelle Genauigkeiten vergleichen
        training_accuracy = training_model_info.get('accuracy', 0.0)
        live_accuracy = live_model_info.get('accuracy', 0.0)
        
        accuracy_improvement = training_accuracy - live_accuracy
        
        # Mindest-Verbesserung prüfen
        if accuracy_improvement < self.min_accuracy_improvement:
            print(f"[MODEL-SYNC] Verbesserung zu gering: {accuracy_improvement:.3f} < {self.min_accuracy_improvement}")
            return False, "Insufficient accuracy improvement"
        
        # Modell-Versionen vergleichen
        training_version = training_model_info.get('version', '')
        live_version = live_model_info.get('version', '')
        
        if training_version == live_version:
            print(f"[MODEL-SYNC] Gleiche Modell-Version: {training_version}")
            return False, "Same model version"
        
        # Modell-Alter prüfen (nicht zu frisch)
        training_created = datetime.fromisoformat(training_model_info.get('created', ''))
        min_age = timedelta(minutes=30)  # Mindestens 30 Minuten alt
        
        if datetime.now() - training_created < min_age:
            print(f"[MODEL-SYNC] Modell zu neu: {training_created}")
            return False, "Model too recent"
        
        # Validierungs-Score prüfen
        validation_score = training_model_info.get('validation_score', 0.0)
        min_validation_score = 0.85
        
        if validation_score < min_validation_score:
            print(f"[MODEL-SYNC] Validierung unzureichend: {validation_score}")
            return False, "Insufficient validation score"
        
        print(f"[MODEL-SYNC] Sync empfohlen: {accuracy_improvement:.3f} Verbesserung")
        return True, f"Accuracy improvement: {accuracy_improvement:.3f}"
        
    except Exception as e:
        print(f"[MODEL-SYNC] Fehler bei Sync-Entscheidung: {e}")
        return False, f"Error: {str(e)}"
```

**Was passiert hier:**
- Modell-Qualität wird intelligent verglichen
- Mindest-Verbesserungschwelle wird geprüft
- Modell-Alter und Validierung werden berücksichtigt
- Automatische Entscheidung für oder gegen Sync

**Warum intelligente Sync-Entscheidung:**
- **Qualitätssicherung**: Nur wirklich bessere Modelle werden übertragen
- **Stabilität**: Verhindert häufige, unnötige Updates
- **Performance**: Reduziert Netzwerk-Traffic und Server-Last
- **Sicherheit**: Validierung verhindert fehlerhafte Modelle

### 3. **Sicherer Modell-Transfer**
```python
def _download_model_from_training_server(self, model_version):
    """Lädt Modell sicher vom Training-Server."""
    try:
        training_url = f"http://{self.training_server['host']}:{self.training_server['port']}"
        
        # Modell-Download anfragen
        response = requests.get(
            f"{training_url}/api/model/download/{model_version}",
            headers={"Authorization": f"Bearer {self.training_server['api_key']}"},
            timeout=300  # 5 Minuten Timeout
        )
        
        if response.status_code != 200:
            raise Exception(f"Download fehlgeschlagen: {response.status_code}")
        
        # Verschlüsselte Modell-Daten empfangen
        encrypted_model_data = response.content
        
        # Modell entschlüsseln
        model_data = self.cipher.decrypt(encrypted_model_data)
        
        # Temporäre Datei erstellen
        temp_model_file = f"temp_model_{model_version}_{int(time.time())}.pkl"
        
        with open(temp_model_file, 'wb') as f:
            f.write(model_data)
        
        # Modell-Integrität prüfen
        if not self._verify_model_integrity(temp_model_file):
            os.remove(temp_model_file)
            raise Exception("Modell-Integrität fehlgeschlagen")
        
        print(f"[MODEL-SYNC] Modell erfolgreich heruntergeladen: {model_version}")
        return temp_model_file
        
    except Exception as e:
        print(f"[MODEL-SYNC] Download-Fehler: {e}")
        return None

def _verify_model_integrity(self, model_file):
    """Prüft Integrität des heruntergeladenen Modells."""
    try:
        # Modell laden und grundlegende Struktur prüfen
        with open(model_file, 'rb') as f:
            model_data = pickle.load(f)
        
        # Erwartete Attribute prüfen
        required_attributes = ['model', 'version', 'accuracy', 'created', 'feature_names']
        
        for attr in required_attributes:
            if attr not in model_data:
                print(f"[MODEL-SYNC] Fehlendes Attribut: {attr}")
                return False
        
        # Modell-Typ prüfen
        model = model_data['model']
        if not hasattr(model, 'predict'):
            print("[MODEL-SYNC] Modell hat keine predict-Methode")
            return False
        
        # Test-Prediction durchführen
        import numpy as np
        test_features = np.zeros((1, len(model_data['feature_names'])))
        prediction = model.predict(test_features)
        
        if prediction is None:
            print("[MODEL-SYNC] Test-Prediction fehlgeschlagen")
            return False
        
        print("[MODEL-SYNC] Modell-Integrität bestätigt")
        return True
        
    except Exception as e:
        print(f"[MODEL-SYNC] Integritätsprüfung fehlgeschlagen: {e}")
        return False
```

**Was passiert hier:**
- Modell wird verschlüsselt vom Training-Server heruntergeladen
- Automatische Entschlüsselung und Integritätsprüfung
- Test-Prediction zur Funktionsprüfung
- Sichere temporäre Speicherung

**Warum sicherer Transfer:**
- **Verschlüsselung**: Modelle sind wertvolles geistiges Eigentum
- **Integrität**: Korrupte Modelle würden Live-System gefährden
- **Authentifizierung**: Nur autorisierte Server können Modelle übertragen
- **Validierung**: Funktionsfähigkeit wird vor Deployment geprüft

### 4. **Live-Server Update mit Rollback**
```python
def _update_live_server_model(self, model_file, model_version):
    """Aktualisiert Modell auf Live-Server mit Rollback-Möglichkeit."""
    try:
        live_url = f"http://{self.live_server['host']}:{self.live_server['port']}"
        
        # Aktuelles Modell als Backup sichern
        if self.backup_models:
            backup_response = requests.post(
                f"{live_url}/api/model/backup",
                headers={"Authorization": f"Bearer {self.live_server['api_key']}"}
            )
            
            if backup_response.status_code != 200:
                print("[MODEL-SYNC] Warnung: Backup fehlgeschlagen")
        
        # Neues Modell hochladen
        with open(model_file, 'rb') as f:
            model_data = f.read()
        
        encrypted_model_data = self.cipher.encrypt(model_data)
        
        files = {'model': ('model.pkl', encrypted_model_data, 'application/octet-stream')}
        data = {'version': model_version}
        
        upload_response = requests.post(
            f"{live_url}/api/model/update",
            files=files,
            data=data,
            headers={"Authorization": f"Bearer {self.live_server['api_key']}"},
            timeout=120
        )
        
        if upload_response.status_code != 200:
            raise Exception(f"Upload fehlgeschlagen: {upload_response.status_code}")
        
        # Modell-Aktivierung
        activate_response = requests.post(
            f"{live_url}/api/model/activate/{model_version}",
            headers={"Authorization": f"Bearer {self.live_server['api_key']}"}
        )
        
        if activate_response.status_code != 200:
            raise Exception(f"Aktivierung fehlgeschlagen: {activate_response.status_code}")
        
        # Performance-Test nach Update
        time.sleep(10)  # Kurz warten für Stabilisierung
        
        performance_test = self._test_live_server_performance()
        
        if not performance_test['success']:
            print("[MODEL-SYNC] Performance-Test fehlgeschlagen - Rollback wird durchgeführt")
            self._rollback_live_server_model()
            return False, "Performance test failed, rollback performed"
        
        print(f"[MODEL-SYNC] Live-Server erfolgreich aktualisiert: {model_version}")
        return True, "Model successfully updated"
        
    except Exception as e:
        print(f"[MODEL-SYNC] Update-Fehler: {e}")
        
        if self.auto_rollback_enabled:
            print("[MODEL-SYNC] Automatisches Rollback wird durchgeführt")
            self._rollback_live_server_model()
        
        return False, f"Update failed: {str(e)}"

def _test_live_server_performance(self):
    """Testet Performance des Live-Servers nach Update."""
    try:
        live_url = f"http://{self.live_server['host']}:{self.live_server['port']}"
        
        # Health-Check
        health_response = requests.get(
            f"{live_url}/api/health",
            headers={"Authorization": f"Bearer {self.live_server['api_key']}"},
            timeout=30
        )
        
        if health_response.status_code != 200:
            return {"success": False, "error": "Health check failed"}
        
        health_data = health_response.json()
        
        # Performance-Metriken prüfen
        response_time = health_data.get('response_time_ms', 0)
        memory_usage = health_data.get('memory_usage_percent', 0)
        cpu_usage = health_data.get('cpu_usage_percent', 0)
        
        # Schwellenwerte prüfen
        if response_time > 500:  # Mehr als 500ms
            return {"success": False, "error": f"Response time too high: {response_time}ms"}
        
        if memory_usage > 90:  # Mehr als 90% RAM
            return {"success": False, "error": f"Memory usage too high: {memory_usage}%"}
        
        if cpu_usage > 80:  # Mehr als 80% CPU
            return {"success": False, "error": f"CPU usage too high: {cpu_usage}%"}
        
        # Test-Detection durchführen
        test_detection_response = requests.post(
            f"{live_url}/api/detect",
            json={"test_data": "performance_test"},
            headers={"Authorization": f"Bearer {self.live_server['api_key']}"},
            timeout=10
        )
        
        if test_detection_response.status_code != 200:
            return {"success": False, "error": "Detection test failed"}
        
        return {
            "success": True,
            "metrics": {
                "response_time_ms": response_time,
                "memory_usage_percent": memory_usage,
                "cpu_usage_percent": cpu_usage
            }
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**Was passiert hier:**
- Automatisches Backup vor Update
- Verschlüsselter Upload des neuen Modells
- Performance-Test nach Aktivierung
- Automatisches Rollback bei Problemen

**Warum Rollback-System:**
- **Ausfallsicherheit**: Live-System bleibt immer funktionsfähig
- **Qualitätssicherung**: Problematische Updates werden automatisch rückgängig gemacht
- **Zero-Downtime**: Keine Unterbrechung des Sicherheitsschutzes
- **Vertrauen**: System kann sicher automatisch updates durchführen

### 5. **Kontinuierliches Monitoring**
```python
def start_continuous_sync(self):
    """Startet kontinuierliche Synchronisation."""
    if self.sync_running:
        print("[MODEL-SYNC] Sync bereits aktiv")
        return
    
    self.sync_running = True
    self.sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
    self.sync_thread.start()
    
    print(f"[MODEL-SYNC] Kontinuierliche Sync gestartet (Intervall: {self.sync_interval} min)")

def _sync_loop(self):
    """Hauptschleife für kontinuierliche Synchronisation."""
    while self.sync_running:
        try:
            print(f"[MODEL-SYNC] Sync-Check: {datetime.now()}")
            
            # Training-Server Status prüfen
            training_status = self._get_training_server_status()
            if not training_status['available']:
                print("[MODEL-SYNC] Training-Server nicht verfügbar")
                time.sleep(60)  # 1 Minute warten
                continue
            
            # Live-Server Status prüfen
            live_status = self._get_live_server_status()
            if not live_status['available']:
                print("[MODEL-SYNC] Live-Server nicht verfügbar")
                time.sleep(60)
                continue
            
            # Modell-Informationen abrufen
            training_model_info = self._get_training_model_info()
            live_model_info = self._get_live_model_info()
            
            # Sync-Entscheidung treffen
            should_sync, reason = self._should_sync_model(training_model_info, live_model_info)
            
            if should_sync:
                print(f"[MODEL-SYNC] Starte Synchronisation: {reason}")
                
                sync_result = self._perform_model_sync(
                    training_model_info['version'],
                    training_model_info,
                    live_model_info
                )
                
                # Statistiken aktualisieren
                self.sync_stats['total_syncs'] += 1
                if sync_result['success']:
                    self.sync_stats['successful_syncs'] += 1
                    self.sync_stats['last_model_version'] = training_model_info['version']
                else:
                    self.sync_stats['failed_syncs'] += 1
                
                self.sync_stats['last_sync'] = datetime.now().isoformat()
                
                # Sync-Historie in Datenbank speichern
                self._save_sync_to_database(sync_result, training_model_info, live_model_info)
                
            else:
                print(f"[MODEL-SYNC] Kein Sync erforderlich: {reason}")
            
            # Nächster Check nach Intervall
            time.sleep(self.sync_interval * 60)
            
        except Exception as e:
            print(f"[MODEL-SYNC] Fehler in Sync-Loop: {e}")
            time.sleep(300)  # 5 Minuten bei Fehlern
```

**Was passiert hier:**
- Kontinuierliche Überwachung beider Server
- Regelmäßige Sync-Checks im konfigurierten Intervall
- Automatische Fehlerbehandlung und Retry-Logik
- Vollständige Statistik-Erfassung

**Warum kontinuierliches Monitoring:**
- **Aktualität**: Neue Bedrohungen werden schnell erkannt
- **Automatisierung**: Keine manuelle Überwachung erforderlich
- **Zuverlässigkeit**: System läuft 24/7 ohne Unterbrechung
- **Skalierbarkeit**: Kann viele Server gleichzeitig überwachen

### 6. **Sync-Statistiken und Reporting**
```python
def get_sync_statistics(self):
    """Gibt detaillierte Sync-Statistiken zurück."""
    try:
        # Aktuelle Statistiken
        stats = self.sync_stats.copy()
        
        # Erfolgsrate berechnen
        if stats['total_syncs'] > 0:
            stats['success_rate'] = stats['successful_syncs'] / stats['total_syncs']
        else:
            stats['success_rate'] = 0.0
        
        # Letzte Syncs aus Datenbank
        conn = sqlite3.connect(self.sync_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT model_version, sync_timestamp, sync_status, 
                   training_accuracy, live_accuracy_after
            FROM sync_history 
            ORDER BY sync_timestamp DESC 
            LIMIT 10
        ''')
        
        recent_syncs = []
        for row in cursor.fetchall():
            recent_syncs.append({
                "model_version": row[0],
                "timestamp": row[1],
                "status": row[2],
                "training_accuracy": row[3],
                "live_accuracy_after": row[4]
            })
        
        conn.close()
        
        # Durchschnittliche Verbesserung berechnen
        cursor.execute('''
            SELECT AVG(live_accuracy_after - live_accuracy_before) as avg_improvement
            FROM sync_history 
            WHERE sync_status = 'success' AND rollback_performed = 0
        ''')
        
        avg_improvement = cursor.fetchone()[0] or 0.0
        
        stats.update({
            "recent_syncs": recent_syncs,
            "average_improvement": avg_improvement,
            "sync_running": self.sync_running
        })
        
        return stats
        
    except Exception as e:
        print(f"[MODEL-SYNC] Fehler bei Statistik-Abruf: {e}")
        return {"error": str(e)}
```

**Was passiert hier:**
- Detaillierte Sync-Statistiken werden berechnet
- Erfolgsraten und Verbesserungen werden gemessen
- Historie der letzten Syncs wird bereitgestellt
- Performance-Metriken für Monitoring

**Warum Statistiken wichtig sind:**
- **Performance-Monitoring**: Wie gut funktioniert das System
- **Optimierung**: Wo können Verbesserungen gemacht werden
- **Compliance**: Nachweis für automatische Verbesserungen
- **Troubleshooting**: Probleme schnell identifizieren

## ❓ **Warum ist automatische Modell-Synchronisation so wichtig?**

### **KI-System Anforderungen:**
1. **Kontinuierliches Lernen**: Neue Angriffsmuster müssen sofort erkannt werden
2. **Zero-Downtime Updates**: Live-System darf nie ungeschützt sein
3. **Qualitätssicherung**: Nur bessere Modelle dürfen produktiv gehen
4. **Automatisierung**: Manueller Prozess ist zu langsam und fehleranfällig

### **Sicherheits-Benefits:**
1. **Aktuelle Bedrohungserkennung**: Neueste Angriffsmuster werden erkannt
2. **Adaptive Sicherheit**: System passt sich automatisch an
3. **Reduzierte False Positives**: Bessere Modelle = weniger Fehlalarme
4. **Proaktiver Schutz**: Bedrohungen werden vor Schäden erkannt

## 🔗 **Verbindungen zu anderen Dateien:**

### **Integration mit:**
- `training_server_enhanced.py` → Neue Modelle werden hier erstellt
- `live_server_enhanced.py` → Modelle werden hier deployed
- `intelligent_data_filter.py` → Qualitätsdaten für Training
- `admin_dashboard_api.py` → Sync-Status im Dashboard

### **Datenfluss:**
1. **Training Server** erstellt verbessertes Modell
2. **Sync Manager** erkennt Verbesserung automatisch
3. **Sicherer Transfer** mit Verschlüsselung und Validierung
4. **Live Server** wird mit Backup und Rollback aktualisiert
5. **Performance-Test** bestätigt erfolgreiche Aktualisierung

## 📚 **Was kannst du hier lernen?**

### **KI-System Architecture:**
1. **Model Lifecycle Management** - Wie KI-Modelle verwaltet werden
2. **Continuous Integration/Deployment** - CI/CD für Machine Learning
3. **A/B Testing** - Performance-Vergleich verschiedener Modelle
4. **Model Versioning** - Versionskontrolle für KI-Modelle
5. **Automated Quality Gates** - Automatische Qualitätsprüfung

### **Distributed Systems:**
1. **Inter-Service Communication** - Server-zu-Server Kommunikation
2. **Fault Tolerance** - Fehlerbehandlung in verteilten Systemen
3. **Rollback Strategies** - Automatische Wiederherstellung
4. **Health Monitoring** - System-Gesundheitsüberwachung
5. **Secure Data Transfer** - Verschlüsselte Datenübertragung

## 🎯 **Zusammenfassung:**

`model_sync_manager.py` ist das **intelligente Synchronisations-Herzstück**:
- **Automatische Qualitätsprüfung** - Nur bessere Modelle werden übertragen
- **Sicherer verschlüsselter Transfer** - Schutz wertvoller KI-Modelle
- **Zero-Downtime Updates** - Live-System bleibt immer geschützt
- **Automatisches Rollback** - Problematische Updates werden rückgängig gemacht
- **Kontinuierliches Monitoring** - 24/7 Überwachung und Verbesserung
- **Detaillierte Statistiken** - Vollständige Nachverfolgbarkeit

Es ist ein perfektes Beispiel für:
- **MLOps (Machine Learning Operations)** - Professionelle KI-Modell-Verwaltung
- **Automated Quality Assurance** - Selbstüberwachende Systeme
- **Fault-Tolerant Architecture** - Ausfallsichere Systemarchitektur
- **Secure Model Deployment** - Sichere KI-Modell-Verteilung
- **Continuous Improvement** - Selbstlernende und sich verbessernde Systeme

**Das ist echte Enterprise KI-Automatisierung!** 🤖
