# 📄 core_config.py - Zentrale System-Konfiguration

## 🎯 **Was ist diese Datei?**

`core_config.py` ist die **zentrale Konfigurations-Datei** des NetzDefender AI Systems. Sie definiert alle wichtigen Parameter für Betriebsmodi, Sicherheitseinstellungen, Machine Learning, Monitoring und Performance-Optimierung.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Betriebsmodi und System-Verhalten**
```python
CONFIG = {
    # === Betriebsmodi ===
    "simulation_mode": True,  # True = Testdaten, False = echte Netzwerkdaten
    "run_mode": "test",  # "test" oder "production"
    "debug_mode": True,  # Erweiterte Debug-Ausgaben
}
```

**Was passiert hier:**
- **Simulation Mode**: Ermöglicht sicheres Testen ohne echte Netzwerkdaten
- **Run Mode**: Unterscheidet zwischen Test- und Produktionsumgebung
- **Debug Mode**: Aktiviert detaillierte Logging-Ausgaben für Entwicklung

**Warum verschiedene Modi:**
- **Entwicklung**: Sichere Entwicklung ohne Produktionsdaten zu gefährden
- **Testing**: Kontrollierte Testumgebung mit simulierten Angriffen
- **Production**: Optimierte Einstellungen für Live-Betrieb
- **Debugging**: Detaillierte Informationen für Problemdiagnose

### 2. **Netzwerk-Monitoring Konfiguration**
```python
# === Netzwerk-Monitoring ===
"scan_interval_seconds": 5,  # Scan-Intervall
"network_interface": "eth0",  # Netzwerk-Interface für Monitoring
"monitor_ports": [22, 80, 443, 3389, 21, 25],  # Überwachte Ports
"packet_capture_enabled": False,  # Paket-Erfassung (erfordert Root)
```

**Was passiert hier:**
- **Scan Interval**: Wie oft das Netzwerk gescannt wird (5 Sekunden)
- **Network Interface**: Welches Netzwerk-Interface überwacht wird
- **Monitor Ports**: Kritische Ports die überwacht werden (SSH, HTTP, HTTPS, RDP, FTP, SMTP)
- **Packet Capture**: Deep Packet Inspection (optional, erfordert Admin-Rechte)

**Warum konfigurierbare Monitoring-Parameter:**
- **Performance**: Scan-Intervall an System-Kapazität anpassen
- **Flexibilität**: Verschiedene Netzwerk-Interfaces unterstützen
- **Fokus**: Nur relevante Ports überwachen für bessere Performance
- **Sicherheit**: Packet Capture nur wenn nötig (Datenschutz)

### 3. **Intelligente Angriffserkennung**
```python
# === Angriffserkennung ===
"max_connections_per_ip": 50,  # Max. Verbindungen pro IP
"suspicious_request_threshold": 100,  # Verdächtige Anfragen pro Minute
"failed_login_threshold": 5,  # Fehlgeschlagene Login-Versuche
"port_scan_detection": True,  # Port-Scan Erkennung
"ddos_detection_enabled": True,  # DDoS-Erkennung
```

**Was passiert hier:**
- **Connection Limits**: Maximale Verbindungen pro IP-Adresse
- **Request Threshold**: Schwellenwert für verdächtige Anfrage-Mengen
- **Login Attempts**: Brute-Force Schutz durch Login-Versuch-Limits
- **Port Scan Detection**: Erkennung von Netzwerk-Reconnaissance
- **DDoS Detection**: Schutz vor Distributed Denial of Service Angriffen

**Warum konfigurierbare Schwellenwerte:**
- **Anpassbarkeit**: Verschiedene Netzwerk-Umgebungen haben verschiedene Normalwerte
- **False Positive Reduction**: Feintuning reduziert Fehlalarme
- **Performance**: Aggressive Einstellungen können System belasten
- **Compliance**: Verschiedene Branchen haben verschiedene Sicherheitsanforderungen

### 4. **Machine Learning Integration**
```python
# === Machine Learning ===
"ml_enabled": True,  # ML-basierte Anomalieerkennung
"ml_model_path": "models/anomaly_detector.pkl",
"ml_training_data_size": 10000,  # Trainingsdaten-Größe
"ml_retrain_interval_hours": 24,  # Modell-Neutraining
```

**Was passiert hier:**
- **ML Enabled**: Aktiviert/deaktiviert Machine Learning Features
- **Model Path**: Speicherort des trainierten ML-Modells
- **Training Data Size**: Anzahl der Datenpunkte für Training
- **Retrain Interval**: Wie oft das Modell neu trainiert wird

**Warum ML-Konfiguration:**
- **Adaptive Security**: ML lernt neue Angriffsmuster automatisch
- **Performance Tuning**: Modell-Größe an verfügbare Ressourcen anpassen
- **Aktualität**: Regelmäßiges Retraining hält Modell aktuell
- **Flexibilität**: ML kann bei Bedarf deaktiviert werden

### 5. **Blacklist & Whitelist Management**
```python
# === Blacklist & Whitelist ===
"blacklist_enabled": True,  # Automatisches Blacklisting
"blacklist_duration_hours": 24,  # Blacklist-Dauer
"whitelist_enabled": True,  # Whitelist-Schutz
"allowed_ips": ["192.168.2.191", "127.0.0.1"],  # Vertrauenswürdige IPs
"auto_unblock_enabled": True,  # Automatisches Entsperren
```

**Was passiert hier:**
- **Blacklist System**: Automatisches Blockieren verdächtiger IPs
- **Duration Control**: Wie lange IPs blockiert bleiben
- **Whitelist Protection**: Vertrauenswürdige IPs werden nie blockiert
- **Allowed IPs**: Liste der immer erlaubten IP-Adressen
- **Auto Unblock**: Automatisches Entsperren nach Ablauf der Zeit

**Warum Blacklist/Whitelist-System:**
- **Automated Response**: Sofortige Reaktion auf erkannte Bedrohungen
- **False Positive Protection**: Whitelist verhindert Sperrung wichtiger IPs
- **Temporary Blocking**: Zeitliche Begrenzung reduziert Kollateralschäden
- **Administrative Control**: Manuelle Kontrolle über erlaubte IPs

### 6. **Umfassendes Logging-System**
```python
# === Logging ===
"enable_logging": True,
"log_path": "logs/security.log",
"log_level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
"log_rotation_enabled": True,
"max_log_size_mb": 100,
"log_backup_count": 5,
```

**Was passiert hier:**
- **Logging Control**: Aktivierung/Deaktivierung des Logging-Systems
- **Log Path**: Speicherort der Log-Dateien
- **Log Level**: Detailgrad der Protokollierung (DEBUG bis CRITICAL)
- **Log Rotation**: Automatische Archivierung großer Log-Dateien
- **Size Management**: Maximale Größe und Anzahl der Log-Backups

**Warum konfigurierables Logging:**
- **Compliance**: Viele Branchen erfordern detaillierte Sicherheitslogs
- **Debugging**: Verschiedene Log-Level für verschiedene Zwecke
- **Storage Management**: Log-Rotation verhindert Festplatte-Überlauf
- **Performance**: Log-Level kann an Systemlast angepasst werden

### 7. **Multi-Channel Benachrichtigungen**
```python
# === Benachrichtigungen ===
"alert_on_attack": True,
"email_alerts_enabled": False,  # E-Mail-Benachrichtigungen
"email_smtp_server": "smtp.gmail.com",
"email_smtp_port": 587,
"email_username": "",  # Zu konfigurieren
"email_password": "",  # Zu konfigurieren
"email_recipients": [],  # E-Mail-Empfänger
"webhook_alerts_enabled": False,  # Webhook-Benachrichtigungen
"webhook_url": "",  # Webhook-URL
```

**Was passiert hier:**
- **Attack Alerts**: Grundlegende Angriffs-Benachrichtigungen
- **Email Integration**: SMTP-Konfiguration für E-Mail-Alerts
- **Webhook Support**: Integration mit externen Systemen (Slack, Teams, etc.)
- **Multi-Recipient**: Mehrere Empfänger für kritische Alerts

**Warum Multi-Channel Alerts:**
- **Reliability**: Mehrere Kanäle erhöhen Zustellwahrscheinlichkeit
- **Integration**: Nahtlose Integration in bestehende IT-Infrastruktur
- **Escalation**: Verschiedene Kanäle für verschiedene Kritikalitätsstufen
- **Automation**: Webhooks ermöglichen automatische Reaktionen

### 8. **API und Web-Interface**
```python
# === API & Web Interface ===
"api_enabled": True,
"api_host": "0.0.0.0",
"api_port": 5000,
"api_auth_required": True,
"api_token": "netzdefender_2025_secure_token",  # In Produktion ändern!
"web_dashboard_enabled": True,
```

**Was passiert hier:**
- **API Control**: Aktivierung der REST API für externe Integration
- **Network Binding**: API auf allen Interfaces verfügbar (0.0.0.0)
- **Port Configuration**: Konfigurierbarer API-Port (Standard: 5000)
- **Authentication**: Token-basierte API-Authentifizierung
- **Web Dashboard**: Aktivierung der Web-Benutzeroberfläche

**Warum API-Konfiguration:**
- **Integration**: Externe Systeme können mit NetzDefender kommunizieren
- **Security**: Authentifizierung schützt vor unbefugtem Zugriff
- **Flexibility**: Port und Binding können an Netzwerk angepasst werden
- **Management**: Web Dashboard für einfache Verwaltung

### 9. **Performance und Resource Management**
```python
# === Performance ===
"max_worker_threads": 4,
"memory_limit_mb": 512,
"cpu_usage_threshold": 80,
"performance_monitoring": True,
```

**Was passiert hier:**
- **Thread Pool**: Maximale Anzahl paralleler Worker-Threads
- **Memory Limits**: Speicher-Obergrenze für das System
- **CPU Threshold**: CPU-Nutzungs-Schwellenwert für Warnungen
- **Performance Monitoring**: Aktivierung der Leistungsüberwachung

**Warum Performance-Konfiguration:**
- **Resource Control**: Verhindert Überlastung des Host-Systems
- **Scalability**: Thread-Pool kann an verfügbare CPU-Kerne angepasst werden
- **Monitoring**: Frühzeitige Erkennung von Performance-Problemen
- **Optimization**: Feintuning für verschiedene Hardware-Konfigurationen

### 10. **Enterprise Deployment Features**
```python
# === Server Deployment ===
"server_mode": False,  # True für Rack-Server Deployment
"systemd_service": True,  # Systemd Service erstellen
"docker_enabled": False,  # Docker Container Support
"cluster_mode": False,  # Multi-Server Cluster
"load_balancer_enabled": False,  # Load Balancing
```

**Was passiert hier:**
- **Server Mode**: Optimierungen für Rack-Server Deployment
- **Service Integration**: Systemd Service für automatischen Start
- **Containerization**: Docker Support für moderne Deployments
- **Clustering**: Multi-Server Setup für High Availability
- **Load Balancing**: Verteilung der Last auf mehrere Instanzen

**Warum Enterprise Features:**
- **Scalability**: System kann von Single-Server bis Cluster skalieren
- **Reliability**: Service-Integration sorgt für automatischen Neustart
- **Modern Deployment**: Docker Support für DevOps-Workflows
- **High Availability**: Cluster-Mode für kritische Umgebungen

## ❓ **Warum ist zentrale Konfiguration so wichtig?**

### **System Administration:**
1. **Single Source of Truth**: Alle Einstellungen an einem Ort
2. **Environment Management**: Verschiedene Configs für Test/Prod
3. **Easy Deployment**: Konfiguration kann einfach angepasst werden
4. **Version Control**: Configs können in Git verwaltet werden

### **Operational Benefits:**
1. **Flexibility**: System kann ohne Code-Änderungen angepasst werden
2. **Troubleshooting**: Probleme können durch Config-Änderungen behoben werden
3. **Performance Tuning**: Optimierung ohne Neucompilierung
4. **Security Hardening**: Sicherheitseinstellungen zentral verwaltbar

## 🔗 **Verbindungen zu anderen Dateien:**

### **Verwendet von:**
- `main.py` → Lädt Konfiguration beim Start
- `detection.py` → Verwendet Schwellenwerte und Modi
- `live_server_enhanced.py` → API und Performance-Einstellungen
- `admin_dashboard_api.py` → Web-Interface Konfiguration
- Alle Commercial Editions → Edition-spezifische Overrides

### **Konfiguration-Hierarchie:**
1. **core_config.py** → Basis-Konfiguration für alle Editionen
2. **home_config.py** → HOME Edition Overrides
3. **business_config.py** → BUSINESS Edition Overrides
4. **enterprise_config.py** → ENTERPRISE Edition Overrides
5. **Environment Variables** → Runtime Overrides

## 📚 **Was kannst du hier lernen?**

### **Configuration Management:**
1. **Centralized Configuration** - Alle Einstellungen an einem Ort
2. **Environment-Specific Configs** - Verschiedene Umgebungen unterstützen
3. **Default Values** - Sinnvolle Standardwerte für alle Parameter
4. **Documentation** - Inline-Kommentare für alle Optionen
5. **Validation** - Konfiguration sollte validiert werden

### **System Design:**
1. **Separation of Concerns** - Konfiguration getrennt von Code
2. **Flexibility** - System ohne Code-Änderungen anpassbar
3. **Maintainability** - Einfache Wartung durch zentrale Konfiguration
4. **Scalability** - Konfiguration für verschiedene Deployment-Größen
5. **Security** - Sichere Defaults und Konfigurationsoptionen

### **Enterprise Software:**
1. **Multi-Environment Support** - Test, Staging, Production
2. **Performance Tuning** - Konfigurierbare Performance-Parameter
3. **Integration Points** - APIs, Webhooks, E-Mail Integration
4. **Monitoring & Logging** - Umfassende Observability-Optionen
5. **Deployment Flexibility** - Verschiedene Deployment-Modi

## 🚀 **Praktische Übungen:**

### **Übung 1: Environment-Specific Configs**
```python
import os

def load_config():
    """Lädt umgebungsspezifische Konfiguration."""
    environment = os.getenv('NETZDEFENDER_ENV', 'development')
    
    if environment == 'production':
        config = PRODUCTION_CONFIG
    elif environment == 'staging':
        config = STAGING_CONFIG
    else:
        config = DEVELOPMENT_CONFIG
    
    # Environment Variables können Configs überschreiben
    for key, value in os.environ.items():
        if key.startswith('NETZDEFENDER_'):
            config_key = key.replace('NETZDEFENDER_', '').lower()
            config[config_key] = value
    
    return config
```

### **Übung 2: Config Validation**
```python
def validate_config(config):
    """Validiert Konfiguration auf Konsistenz."""
    errors = []
    
    # Port-Bereiche prüfen
    if not (1024 <= config.get('api_port', 5000) <= 65535):
        errors.append("API Port muss zwischen 1024 und 65535 liegen")
    
    # Speicher-Limits prüfen
    if config.get('memory_limit_mb', 512) < 128:
        errors.append("Memory Limit sollte mindestens 128MB sein")
    
    # E-Mail Konfiguration prüfen
    if config.get('email_alerts_enabled') and not config.get('email_username'):
        errors.append("E-Mail Username erforderlich wenn E-Mail Alerts aktiviert")
    
    # ML Konfiguration prüfen
    if config.get('ml_enabled') and not os.path.exists(config.get('ml_model_path', '')):
        errors.append("ML Model Pfad existiert nicht")
    
    return errors
```

## 🎯 **Zusammenfassung:**

`core_config.py` ist das **Konfigurations-Herzstück**:
- **Zentrale Steuerung** - Alle wichtigen System-Parameter an einem Ort
- **Multi-Mode Support** - Test, Debug und Production Modi
- **Flexible Security** - Konfigurierbare Sicherheitsparameter
- **Performance Tuning** - Anpassbare Performance-Einstellungen
- **Enterprise Ready** - Clustering, Load Balancing, Service Integration
- **Integration Points** - APIs, Webhooks, E-Mail, Datenbanken

Es ist ein perfektes Beispiel für:
- **Configuration Management** - Professionelle Konfigurations-Verwaltung
- **System Flexibility** - Anpassbarkeit ohne Code-Änderungen
- **Enterprise Architecture** - Skalierbare und wartbare Konfiguration
- **Security by Configuration** - Sicherheit durch richtige Einstellungen
- **Operational Excellence** - Einfache Administration und Troubleshooting

**Das ist professionelles Konfigurations-Management!** ⚙️
