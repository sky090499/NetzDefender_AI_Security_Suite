# 📚 NetzDefender AI Security Suite - Vollständige Anleitung

## 📋 Inhaltsverzeichnis

1. [System-Übersicht](#system-übersicht)
2. [Installation & Setup](#installation--setup)
3. [Kommerzielle Editionen](#kommerzielle-editionen)
4. [System-Modi](#system-modi)
5. [Multi-Server Architektur](#multi-server-architektur)
6. [Admin Dashboard](#admin-dashboard)
7. [Desktop-Anwendungen](#desktop-anwendungen)
8. [Lizenz-System](#lizenz-system)
9. [Konfiguration](#konfiguration)
10. [Troubleshooting](#troubleshooting)
11. [API-Dokumentation](#api-dokumentation)
12. [Erweiterte Sicherheitsfunktionen](#erweiterte-sicherheitsfunktionen)
13. [Erweiterte Features](#erweiterte-features)

---

## 🎯 System-Übersicht

### Was ist NetzDefender AI?

NetzDefender AI ist eine intelligente, KI-basierte Netzwerk-Sicherheitslösung, die automatisch Cyberangriffe erkennt, Angreifer blockiert und Ihr Netzwerk in Echtzeit schützt.

### Hauptfunktionen:

- ✅ **KI-basierte Angriffserkennung** - Erkennt unbekannte Bedrohungen
- ✅ **Automatische IP-Blacklisting** - Blockiert Angreifer sofort
- ✅ **Multi-Server Architektur** - Live, Training, Test Server
- ✅ **Intelligente Datenfilterung** - Lernt nur aus echten Angriffen
- ✅ **Zentrale Verwaltung** - Admin Dashboard für alle Server
- ✅ **3 Kommerzielle Editionen** - HOME, BUSINESS, ENTERPRISE
- ✅ **Integrierte VPN** (Enterprise) - Sicherer Remote-Zugang
- ✅ **Automatische Backups** (Enterprise) - Datenschutz
- ✅ **Desktop & Web Apps** - Benutzerfreundliche Oberflächen
- ✅ **Zero-Day Protection** - Erkennt bisher unbekannte Bedrohungen
- ✅ **Verhaltensanalyse** - Erkennt anomales Verhalten mit ML
- ✅ **Sandboxing** - Analysiert verdächtige Dateien sicher
- ✅ **Threat Intelligence** - Integration mit externen Bedrohungsdatenbanken

---

## 🚀 Installation & Setup

### Systemanforderungen:

- **Betriebssystem**: Windows 10/11, Linux, macOS
- **Python**: Version 3.8 oder höher
- **RAM**: Mindestens 4GB (8GB empfohlen)
- **Festplatte**: 2GB freier Speicherplatz
- **Netzwerk**: Internetverbindung für Updates

### Schritt 1: Python Installation prüfen

```batch
python --version
```

Falls Python nicht installiert ist:
1. Gehen Sie zu [python.org](https://python.org)
2. Laden Sie Python 3.8+ herunter
3. Installieren Sie mit "Add to PATH" Option

### Schritt 2: NetzDefender installieren

**Option A: Alle Editionen installieren**
```batch
cd NetzDefender_AI_Security_Suite\08_Installation
Quick_Install.bat
```

**Option B: Einzelne Edition starten**
```batch
cd NetzDefender_AI_Security_Suite\08_Installation
START_NETZDEFENDER_ORGANIZED.bat
```

### Schritt 3: Erste Konfiguration

1. Wählen Sie Ihre Edition (HOME/BUSINESS/ENTERPRISE)
2. Wählen Sie den Modus (Live/Training/Test/Hybrid)
3. Geben Sie Ihre Lizenz ein (falls erforderlich)
4. Konfigurieren Sie Netzwerk-Einstellungen

---

## 💼 Kommerzielle Editionen

### 🏠 HOME Edition (29€/Jahr)

**Zielgruppe**: Privatnutzer, kleine Büros

**Features**:
- ✅ Schutz für bis zu 10 Geräte
- ✅ Basis KI-Angriffserkennung
- ✅ Automatische IP-Blacklisting
- ✅ Email-Benachrichtigungen
- ✅ Basis-Logging
- ✅ Web-Dashboard
- ✅ Community Support

**Installation**:
```batch
cd 02_Commercial_Editions\HOME
install_home.bat
```

**Konfiguration**: `09_Configuration\home_config.py`

### 🏢 BUSINESS Edition (199€/Monat)

**Zielgruppe**: KMU, mittlere Unternehmen

**Features**:
- ✅ Schutz für bis zu 1.000 Geräte
- ✅ Erweiterte KI-Algorithmen
- ✅ REST API-Zugang
- ✅ Multi-User Support
- ✅ Compliance-Reports
- ✅ SIEM-Integration
- ✅ Erweiterte Benachrichtigungen
- ✅ Business Support

**Installation**:
```batch
cd 02_Commercial_Editions\BUSINESS
# Lizenz erforderlich
```

**Konfiguration**: `09_Configuration\business_config.py`

### 🏭 ENTERPRISE Edition (1.999€/Monat)

**Zielgruppe**: Große Unternehmen, Konzerne

**Features**:
- ✅ Unbegrenzte Geräte/Benutzer
- ✅ Integrierte VPN-Server
- ✅ Automatische Backup-Systeme
- ✅ White-Label Option
- ✅ High-Availability Clustering
- ✅ Advanced Threat Intelligence
- ✅ Custom Integrations
- ✅ 24/7 Premium Support

**Installation**:
```batch
cd 02_Commercial_Editions\ENTERPRISE
# Enterprise-Lizenz erforderlich
```

**Konfiguration**: `09_Configuration\enterprise_config.py`

---

## 🔧 System-Modi

### 1. Live-Modus 🔴
**Zweck**: Produktions-Schutz in Echtzeit

**Funktionen**:
- Echte Netzwerk-Überwachung
- Sofortige Angreifer-Blockierung
- Automatische Benachrichtigungen
- Performance-optimiert

**Verwendung**:
```python
# Beim Start wählen: "1 - Live Mode"
```

### 2. Training-Modus 🎓
**Zweck**: KI lernt neue Angriffsmuster

**Funktionen**:
- Sammelt Angriffsdaten
- Trainiert KI-Modelle
- Intelligente Datenfilterung
- Modell-Optimierung

**Verwendung**:
```python
# Beim Start wählen: "2 - Training Mode"
```

### 3. Test-Modus 🧪
**Zweck**: Validierung neuer Modelle

**Funktionen**:
- Testet KI-Modelle
- Simuliert Angriffe
- Performance-Messungen
- Qualitätssicherung

**Verwendung**:
```python
# Beim Start wählen: "3 - Test Mode"
```

### 4. Hybrid-Modus ⚡
**Zweck**: Live-Schutz + Training gleichzeitig

**Funktionen**:
- Produktions-Schutz
- Kontinuierliches Lernen
- Automatische Verbesserung
- Optimale Performance

**Verwendung**:
```python
# Beim Start wählen: "4 - Hybrid Mode"
```

### 5. Offline-Modus 📴
**Zweck**: Lokaler Betrieb ohne Internet

**Funktionen**:
- Lokale KI-Modelle
- Keine Cloud-Verbindung
- Basis-Schutz
- Datenschutz-optimiert

**Verwendung**:
```python
# Beim Start wählen: "5 - Offline Mode"
```

---

## 🖥️ Multi-Server Architektur

### Live Server 🔴
**Datei**: `03_Multi_Server_AI\live_server_enhanced.py`

**Zweck**: Produktions-Schutz in Echtzeit

**Features**:
- Echte Angriffserkennung
- Automatische IP-Blockierung
- Performance-Monitoring
- API-Endpunkte

**Starten**:
```batch
cd 03_Multi_Server_AI
python live_server_enhanced.py
```

**API-Endpunkte**:
- `GET /api/status` - Server-Status
- `POST /api/detect` - Angriff prüfen
- `GET /api/model/info` - Modell-Informationen
- `POST /api/model/update` - Modell aktualisieren

### Training Server 🎓
**Datei**: `03_Multi_Server_AI\training_server_enhanced.py`

**Zweck**: KI-Training und Modell-Entwicklung

**Features**:
- Datensammlung
- Intelligente Filterung
- Modell-Training
- Qualitätskontrolle

**Starten**:
```batch
cd 03_Multi_Server_AI
python training_server_enhanced.py
```

**Intelligenter Datenfilter**:
```python
# Automatische Filterung von:
- False Positives
- Irrelevante Daten
- Spam/Noise
- Doppelte Einträge
```

### Sync Manager 🔄
**Datei**: `03_Multi_Server_AI\model_sync_manager.py`

**Zweck**: Automatische Modell-Synchronisation

**Features**:
- Verschlüsselte Übertragung
- Automatische Backups
- Rollback-Funktion
- Validierung

**Starten**:
```batch
cd 03_Multi_Server_AI
python model_sync_manager.py
```

**Sync-Prozess**:
1. Training Server erstellt neues Modell
2. Sync Manager prüft Qualität (>2% Verbesserung)
3. Verschlüsselte Übertragung zum Live Server
4. Automatisches Backup des alten Modells
5. Live Server lädt neues Modell
6. Performance-Überwachung
7. Rollback bei Problemen

---

## 📊 Admin Dashboard

### Zugang
**URL**: `http://localhost:8080/admin`
**Datei**: `04_Admin_Dashboard\admin_dashboard_api.py`

### Features

#### 1. Server-Übersicht
- ✅ Live Server Status
- ✅ Training Server Status  
- ✅ Test Server Status
- ✅ Sync Manager Status

#### 2. Real-time Monitoring
- ✅ CPU/RAM Verbrauch
- ✅ Netzwerk-Traffic
- ✅ Angriffs-Statistiken
- ✅ Performance-Metriken

#### 3. Alert-Management
- ✅ Aktive Warnungen
- ✅ Alert-Historie
- ✅ Benachrichtigungs-Einstellungen
- ✅ Eskalations-Regeln

#### 4. Modell-Management
- ✅ Modell-Versionen
- ✅ Sync-Status
- ✅ Performance-Vergleich
- ✅ Rollback-Funktionen

### Starten:
```batch
cd 04_Admin_Dashboard
python admin_dashboard_api.py
```

### Dashboard-Funktionen:

#### Server neustarten:
```javascript
// Über Web-Interface
POST /api/servers/restart
{
    "server": "live|training|test"
}
```

#### Sync erzwingen:
```javascript
POST /api/sync/force
{
    "source": "training",
    "target": "live"
}
```

#### Alerts bestätigen:
```javascript
POST /api/alerts/acknowledge
{
    "alert_id": 123
}
```

---

## 💻 Desktop-Anwendungen

### Core Desktop App
**Ordner**: `05_Desktop_Apps\Core_Desktop_App`

**Features**:
- ✅ Native Desktop-Oberfläche
- ✅ System-Tray Integration
- ✅ Real-time Benachrichtigungen
- ✅ Offline-Funktionalität

### Installation:
```batch
cd 05_Desktop_Apps\Core_Desktop_App
install.bat
```

### Build von Quelle:
```batch
cd 05_Desktop_Apps\Core_Desktop_App
build.bat
```

### Verwendung:
1. App startet automatisch mit Windows
2. Icon erscheint in System-Tray
3. Rechtsklick für Menü
4. Doppelklick für Hauptfenster

---

## 🔐 Lizenz-System

### Lizenz-Manager
**Datei**: `06_Licensing_System\license_manager.py`

### Lizenz-Typen:

#### HOME Lizenz
- **Preis**: 29€/Jahr
- **Geräte**: 10
- **Support**: Community

#### BUSINESS Lizenz  
- **Preis**: 199€/Monat
- **Geräte**: 1.000
- **Support**: Business

#### ENTERPRISE Lizenz
- **Preis**: 1.999€/Monat
- **Geräte**: Unbegrenzt
- **Support**: 24/7 Premium

### Lizenz aktivieren:
```python
from license_manager import LicenseManager

# Lizenz aktivieren
license_mgr = LicenseManager()
result = license_mgr.activate_license("IHRE-LIZENZ-SCHLÜSSEL")

if result['success']:
    print("Lizenz erfolgreich aktiviert!")
else:
    print(f"Fehler: {result['error']}")
```

### Lizenz prüfen:
```python
# Lizenz-Status prüfen
status = license_mgr.validate_license()
print(f"Edition: {status['edition']}")
print(f"Gültig bis: {status['expires']}")
print(f"Geräte: {status['devices_used']}/{status['devices_max']}")
```

---

## ⚙️ Konfiguration

### Konfigurationsdateien:

#### Core System
**Datei**: `09_Configuration\core_config.py`
```python
# Basis-Einstellungen
NETWORK_INTERFACE = "auto"
SCAN_INTERVAL = 5
LOG_LEVEL = "INFO"
BLACKLIST_FILE = "blacklist.txt"
```

#### HOME Edition
**Datei**: `09_Configuration\home_config.py`
```python
# HOME-spezifische Einstellungen
MAX_DEVICES = 10
ML_MODEL = "basic"
NOTIFICATIONS = ["email"]
SUPPORT_LEVEL = "community"
```

#### BUSINESS Edition
**Datei**: `09_Configuration\business_config.py`
```python
# BUSINESS-spezifische Einstellungen
MAX_DEVICES = 1000
ML_MODEL = "advanced"
API_ACCESS = True
COMPLIANCE_REPORTS = True
MULTI_USER = True
```

#### ENTERPRISE Edition
**Datei**: `09_Configuration\enterprise_config.py`
```python
# ENTERPRISE-spezifische Einstellungen
MAX_DEVICES = -1  # Unbegrenzt
VPN_ENABLED = True
BACKUP_ENABLED = True
WHITE_LABEL = True
CLUSTERING = True
```

### Konfiguration ändern:

1. Entsprechende Datei in `09_Configuration\` öffnen
2. Parameter anpassen
3. System neustarten

---

## 🔧 Troubleshooting

### Häufige Probleme:

#### Problem: Python nicht gefunden
**Lösung**:
```batch
# Python installieren
# Von python.org herunterladen
# "Add to PATH" aktivieren
```

#### Problem: Port bereits belegt
**Lösung**:
```python
# In Konfiguration anderen Port wählen
SERVER_PORT = 8081  # Statt 8080
```

#### Problem: Lizenz ungültig
**Lösung**:
```python
# Lizenz neu aktivieren
python license_manager.py --activate NEUER-SCHLÜSSEL
```

#### Problem: KI-Modell lädt nicht
**Lösung**:
```batch
# Modell-Cache löschen
del models\*.pkl
# System neustarten
```

### Log-Dateien:

#### System-Logs:
- `01_Core_System\logs\system.log`
- `01_Core_System\logs\attack_log.json`

#### Server-Logs:
- `03_Multi_Server_AI\logs\live_server.log`
- `03_Multi_Server_AI\logs\training_server.log`

#### Dashboard-Logs:
- `04_Admin_Dashboard\logs\dashboard.log`

---

## 🔌 API-Dokumentation

### Live Server API

#### Angriff prüfen:
```http
POST /api/detect
Content-Type: application/json

{
    "ip": "192.168.1.100",
    "payload": "suspicious_data",
    "timestamp": "2025-01-01T12:00:00Z"
}
```

**Antwort**:
```json
{
    "threat_detected": true,
    "confidence": 0.95,
    "threat_type": "port_scan",
    "action": "blocked"
}
```

#### Server-Status:
```http
GET /api/status
```

**Antwort**:
```json
{
    "status": "running",
    "uptime": "2d 5h 30m",
    "model_version": "v2.1.0",
    "threats_blocked": 1247
}
```

### Training Server API

#### Training starten:
```http
POST /api/training/start
Content-Type: application/json

{
    "dataset": "latest",
    "epochs": 100,
    "learning_rate": 0.001
}
```

#### Training-Status:
```http
GET /api/training/status
```

**Antwort**:
```json
{
    "status": "training",
    "progress": 75,
    "accuracy": 0.94,
    "eta": "15 minutes"
}
```

### Admin Dashboard API

#### Server neustarten:
```http
POST /api/servers/restart
Content-Type: application/json

{
    "server": "live",
    "force": false
}
```

#### Alerts abrufen:
```http
GET /api/alerts?status=active&limit=50
```

---

## 🚀 Erweiterte Features

### 1. VPN-Server (Enterprise)

**Datei**: `02_Commercial_Editions\ENTERPRISE\core\vpn_manager.py`

**Features**:
- ✅ OpenVPN-basiert
- ✅ Automatische Zertifikate
- ✅ Client-Management
- ✅ Firewall-Integration

**Starten**:
```python
from vpn_manager import VPNManager

vpn = VPNManager()
vpn.start_server()
vpn.create_client_config("user1")
```

### 2. Backup-System (Enterprise)

**Datei**: `02_Commercial_Editions\ENTERPRISE\core\backup_manager.py`

**Features**:
- ✅ Automatische Backups
- ✅ Verschlüsselung
- ✅ Multi-Destination (Local, AWS, Azure)
- ✅ Restore-Funktionen

**Konfiguration**:
```python
BACKUP_CONFIG = {
    'schedule': 'daily',
    'destinations': ['local', 'aws'],
    'encryption': True,
    'retention': 30  # Tage
}
```

### 3. Intelligenter Datenfilter

**Datei**: `03_Multi_Server_AI\intelligent_data_filter.py`

**Funktionen**:
- ✅ False-Positive Erkennung
- ✅ Relevanz-Bewertung
- ✅ Automatische Kategorisierung
- ✅ Qualitäts-Scoring

**Verwendung**:
```python
from intelligent_data_filter import DataFilter

filter = DataFilter()
result = filter.filter_data(raw_data)

if result['quality_score'] > 0.8:
    # Daten für Training verwenden
    training_data.append(result['filtered_data'])
```

### 4. Multi-Server Orchestration

**Datei**: `03_Multi_Server_AI\server_manager.py`

**Features**:
- ✅ Automatische Server-Verwaltung
- ✅ Load Balancing
- ✅ Failover-Mechanismen
- ✅ Health Monitoring

**Starten**:
```batch
cd 03_Multi_Server_AI
python server_manager.py
```

---

## 📈 Performance-Optimierung

### 1. Hardware-Empfehlungen:

#### Minimum:
- **CPU**: 4 Kerne, 2.5 GHz
- **RAM**: 8 GB
- **SSD**: 100 GB

#### Empfohlen:
- **CPU**: 8 Kerne, 3.0 GHz
- **RAM**: 16 GB
- **SSD**: 500 GB
- **GPU**: NVIDIA GTX 1060+ (für KI-Training)

### 2. Netzwerk-Optimierung:

```python
# In Konfiguration:
NETWORK_BUFFER_SIZE = 65536
MAX_CONNECTIONS = 1000
TIMEOUT = 30
```

### 3. KI-Modell Optimierung:

```python
# Training-Parameter:
BATCH_SIZE = 32
LEARNING_RATE = 0.001
EPOCHS = 100
VALIDATION_SPLIT = 0.2
```

---

## 🛡️ Sicherheits-Best Practices

### 1. Netzwerk-Sicherheit:
- ✅ Firewall-Regeln konfigurieren
- ✅ VPN für Remote-Zugang nutzen
- ✅ Regelmäßige Updates
- ✅ Starke Passwörter

### 2. System-Härtung:
- ✅ Nicht benötigte Dienste deaktivieren
- ✅ Log-Monitoring aktivieren
- ✅ Backup-Strategien implementieren
- ✅ Incident Response Plan

### 3. Compliance:
- ✅ DSGVO-konforme Datenverarbeitung
- ✅ Audit-Logs aktivieren
- ✅ Verschlüsselung verwenden
- ✅ Zugriffskontrollen

---

## 📞 Support & Hilfe

### Community Support (HOME):
- **Forum**: https://netzdefender.ai/forum
- **Wiki**: https://wiki.netzdefender.ai
- **FAQ**: https://netzdefender.ai/faq

### Business Support (BUSINESS):
- **Email**: business@netzdefender.ai
- **Telefon**: +49 (0) 800 123 4567
- **Ticket-System**: https://support.netzdefender.ai

### Premium Support (ENTERPRISE):
- **24/7 Hotline**: +49 (0) 800 999 8888
- **Dedicated Manager**: Ihr persönlicher Ansprechpartner
- **On-Site Support**: Bei kritischen Problemen

---

## 🔄 Updates & Wartung

### Automatische Updates:
```python
# In Konfiguration aktivieren:
AUTO_UPDATE = True
UPDATE_CHANNEL = "stable"  # stable, beta, dev
```

### Manuelle Updates:
```batch
cd 08_Installation
python update_system.py --check
python update_system.py --install
```

### Wartungsaufgaben:
- **Täglich**: Log-Rotation, Backup-Prüfung
- **Wöchentlich**: System-Updates, Performance-Check
- **Monatlich**: Sicherheits-Audit, Kapazitäts-Planung

---

## 📊 Monitoring & Metriken

### Key Performance Indicators (KPIs):

#### Sicherheits-Metriken:
- **Angriffe erkannt**: Anzahl pro Tag/Woche/Monat
- **False Positives**: Rate der Fehlalarme
- **Response Time**: Zeit bis zur Blockierung
- **Coverage**: Prozent des überwachten Traffics

#### System-Metriken:
- **Uptime**: Verfügbarkeit in %
- **CPU/RAM Usage**: Ressourcenverbrauch
- **Network Throughput**: Datenverarbeitung
- **Model Accuracy**: KI-Modell Genauigkeit

### Monitoring-Tools:
- **Grafana**: Für Dashboards
- **Prometheus**: Für Metriken
- **ELK Stack**: Für Log-Analyse
- **Nagios**: Für Alerting

---

## 🛡️ Erweiterte Sicherheitsfunktionen

### 1. Zero-Day Protection

Die Zero-Day Protection erkennt bisher unbekannte Bedrohungen durch eine Kombination aus:
- **Verhaltensanalyse** - Überwacht Systemaktivitäten auf Anomalien
- **Heuristische Analyse** - Erkennt verdächtige Muster
- **Threat Intelligence** - Nutzt globale Bedrohungsdaten

```python
# Konfiguration in config.py
ZERO_DAY_PROTECTION = {
    'enabled': True,
    'sensitivity': 'high',  # low, medium, high
    'auto_block': True
}
```

### 2. Verhaltensanalyse

Die Verhaltensanalyse nutzt Machine Learning, um anomales Verhalten zu erkennen:

- **Überwachte Merkmale**:
  - CPU- und Speichernutzung
  - Netzwerkverbindungen
  - Dateisystemänderungen
  - Prozessaktivitäten

```python
# Beispiel für Verhaltensanalyse-API
response = requests.post(
    "http://localhost:5005/api/security/analyze/behavior",
    json={
        "cpu_usage": 85.5,
        "memory_usage": 45.2,
        "network_connections": 12
    }
)
```

### 3. Sandboxing

Analysiert verdächtige Dateien in einer sicheren Umgebung:

- **Statische Analyse**: Untersuchung der Dateieigenschaften
- **Dynamische Analyse**: Ausführung in isolierter Umgebung
- **Verhaltensanalyse**: Überwachung der Systemaufrufe

```python
# Beispiel für Sandbox-Analyse
with open("verdaechtig.exe", "rb") as f:
    files = {'file': f}
    response = requests.post(
        "http://localhost:5005/api/security/sandbox/analyze", 
        files=files
    )
```

### 4. Whitelist/Blacklist Management

- **Whitelist**: Bekannte vertrauenswürdige Hashes
- **Blacklist**: Bekannte bösartige Hashes

```python
# Beispiel für Whitelist-Verwaltung
response = requests.post(
    "http://localhost:5005/api/security/whitelist",
    json={"hash": "a1b2c3d4..."}
)
```

### 5. Integration mit Threat Intelligence

- Automatische Abfrage von Bedrohungsdatenbanken
- Teilen von Bedrohungsinformationen
- Anpassbare Vertrauensstufen

```python
THREAT_INTELLIGENCE = {
    'enabled': True,
    'sources': ['virustotal', 'alienvault'],
    'update_interval': 3600  # Sekunden
}
```

### Konfiguration

Die erweiterten Sicherheitsfunktionen können in der `config.py` angepasst werden:

```python
# Erweiterte Sicherheit
ADVANCED_SECURITY = {
    'zero_day_protection': {
        'enabled': True,
        'sensitivity': 'high'
    },
    'behavioral_analysis': {
        'model_path': 'models/behavioral_model.joblib',
        'threshold': -0.3
    },
    'sandbox': {
        'enabled': True,
        'timeout': 30,
        'max_file_size': 50  # MB
    }
}
```

## 🎯 Fazit

NetzDefender AI ist eine umfassende, KI-basierte Sicherheitslösung, die:

✅ **Automatischen Schutz** vor Cyberangriffen bietet
✅ **Kontinuierlich lernt** und sich verbessert
✅ **Skalierbar** von Heimnetzwerken bis Enterprise ist
✅ **Einfach zu bedienen** und zu verwalten ist
✅ **Professionellen Support** und Updates bietet

**Für weitere Fragen oder Support kontaktieren Sie uns unter support@netzdefender.ai**

---

*© 2025 NetzDefender AI Security Suite - Alle Rechte vorbehalten*
