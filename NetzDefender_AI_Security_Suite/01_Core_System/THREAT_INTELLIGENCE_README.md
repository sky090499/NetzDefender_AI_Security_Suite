# 🔍 Threat Intelligence System - NetzDefender AI

## 🎯 Übersicht

Das **Threat Intelligence System** ist das Herzstück der professionellen Bedrohungserkennung in NetzDefender AI. Es integriert das **MITRE ATT&CK Framework** und **externe Threat Intelligence Feeds** für eine umfassende Bedrohungsanalyse.

## 🚀 Features

### ✅ **MITRE ATT&CK Integration**
- **Vollständige Technik-Datenbank** mit allen Enterprise-Techniken
- **Automatische Angriffsklassifikation** nach MITRE-Standards
- **Angriffsketten-Erkennung** über mehrere Taktiken
- **Schweregrad-Bewertung** basierend auf MITRE-Klassifikation

### ✅ **Threat Intelligence Feeds**
- **AbuseIPDB** - IP-Reputation und Missbrauch-Scores
- **VirusTotal** - Umfassende Bedrohungsanalyse
- **AlienVault OTX** - Open Threat Exchange
- **ThreatFox** - Kostenlose Malware-Indikatoren
- **URLhaus** - Schädliche URL-Erkennung

### ✅ **Intelligente Bedrohungserkennung**
- **Verhaltensanalyse** für unbekannte Bedrohungen
- **Netzwerkanalyse** mit ML-basierter Anomalie-Erkennung
- **Automatische Anreicherung** von Erkennungen
- **Konfidenz-basierte Bewertung** aller Bedrohungen

### ✅ **Enterprise-Features**
- **REST API** für Integration in bestehende Systeme
- **Automatische Response-Playbooks**
- **Compliance-Berichte** für Audit-Zwecke
- **Multi-Tenant Support** für große Organisationen

## 🔧 Installation & Konfiguration

### **1. Automatische Installation**

```bash
# Das System wird automatisch mit NetzDefender AI installiert
# Keine zusätzlichen Schritte erforderlich
```

### **2. Konfiguration der Threat Feeds**

```python
# config/threat_intelligence_config.py bearbeiten

THREAT_FEEDS_CONFIG = {
    'abuseipdb': {
        'enabled': True,  # Aktivieren
        'api_key': 'DEIN_API_KEY_HIER',  # API-Key eingeben
        'rate_limit': 1000,
        'timeout': 10
    },
    
    'virustotal': {
        'enabled': True,  # Aktivieren
        'api_key': 'DEIN_API_KEY_HIER',  # API-Key eingeben
        'rate_limit': 500,
        'timeout': 15
    }
}
```

### **3. API-Keys erhalten**

- **AbuseIPDB**: https://www.abuseipdb.com/api
- **VirusTotal**: https://www.virustotal.com/gui/join-us
- **AlienVault OTX**: Kostenlos, optional API-Key

## 📊 Verwendung

### **1. Automatische Bedrohungserkennung**

Das System läuft automatisch im Hintergrund und analysiert alle Netzwerkaktivitäten:

```python
# Wird automatisch vom Detektor aufgerufen
threat_result = detector._threat_intelligence_analysis(ip, connection_data)
```

### **2. Manuelle Bedrohungsanalyse**

```python
from core.threat_intelligence import ThreatIntelligenceManager

# Erstelle Threat Intelligence Manager
threat_manager = ThreatIntelligenceManager(config)

# Analysiere Netzwerkdaten
detection_data = {
    'type': 'port_scan',
    'source_ip': '192.168.1.100',
    'ports': [22, 80, 443, 8080, 3389],
    'volume': 150
}

# Führe MITRE-Klassifikation durch
classification = threat_manager.analyze_detection(detection_data)
print(f"Erkannte Techniken: {classification['mitre_techniques']}")
```

### **3. Threat Intelligence abfragen**

```python
# Hole Threat Intelligence für eine IP
intelligence = threat_manager.get_intelligence('192.168.1.100', 'ip')

if intelligence:
    print(f"Bedrohungsniveau: {intelligence.threat_level}")
    print(f"Konfidenz: {intelligence.confidence}")
    print(f"Quelle: {intelligence.source}")
```

## 🌐 REST API

### **API-Endpunkte**

#### **Health Check**
```bash
GET /health
```

#### **MITRE ATT&CK**
```bash
# Alle Techniken
GET /api/mitre/techniques

# Alle Taktiken
GET /api/mitre/tactics

# Angriff klassifizieren
POST /api/mitre/classify
{
    "type": "port_scan",
    "source_ip": "192.168.1.100",
    "ports": [22, 80, 443]
}
```

#### **Threat Intelligence**
```bash
# Intelligence für Indikator
GET /api/intelligence/indicator/ip/192.168.1.100

# Netzwerkdaten analysieren
POST /api/intelligence/analyze
{
    "network_data": {...}
}
```

#### **Statistiken & Export**
```bash
# Angriffsstatistiken
GET /api/statistics/attacks?timeframe=30

# MITRE-Matrix exportieren
GET /api/export/mitre-matrix

# Konfiguration abrufen
GET /api/config

# Konfiguration aktualisieren
POST /api/config
{
    "threat_feeds": {...}
}
```

### **API starten**

```bash
# Direkt starten
python api/threat_intelligence_api.py

# Oder in NetzDefender AI integriert
# Läuft automatisch mit dem Hauptsystem
```

## 📈 MITRE ATT&CK Matrix

### **Taktiken (Tactics)**

1. **TA0043 - Reconnaissance** - Aufklärung
2. **TA0001 - Initial Access** - Erster Zugang
3. **TA0002 - Execution** - Ausführung
4. **TA0003 - Persistence** - Persistenz
5. **TA0004 - Privilege Escalation** - Rechteerweiterung
6. **TA0005 - Defense Evasion** - Verteidigungsumgehung
7. **TA0006 - Credential Access** - Zugang zu Anmeldedaten
8. **TA0007 - Discovery** - Entdeckung
9. **TA0008 - Lateral Movement** - Seitliche Bewegung
10. **TA0009 - Collection** - Sammlung
11. **TA0011 - Command and Control** - Befehlssteuerung
12. **TA0010 - Exfiltration** - Datenabfluss
13. **TA0040 - Impact** - Auswirkung

### **Wichtige Techniken**

- **T1595.001 - Port Scan** - Port-Scanning
- **T1110 - Brute Force** - Brute-Force-Angriffe
- **T1046 - Network Service Discovery** - Netzwerkdienst-Entdeckung
- **T1071 - Standard Application Layer Protocol** - Standard-Protokolle
- **T1566 - Phishing** - Phishing-Angriffe

## 🔍 Bedrohungserkennung

### **Erkennungsmethoden**

1. **Signatur-basierte Erkennung**
   - Bekannte Angriffsmuster
   - MITRE ATT&CK Techniken
   - Threat Intelligence Feeds

2. **Verhaltensbasierte Erkennung**
   - Anomale Netzwerkaktivitäten
   - ML-basierte Anomalie-Erkennung
   - Statistische Abweichungen

3. **Kontext-basierte Erkennung**
   - Geografische Standorte
   - Zeitliche Muster
   - Netzwerk-Topologie

### **Konfidenz-Bewertung**

- **0.0 - 0.3**: Niedrige Konfidenz
- **0.3 - 0.6**: Mittlere Konfidenz
- **0.6 - 0.8**: Hohe Konfidenz
- **0.8 - 1.0**: Sehr hohe Konfidenz

### **Bedrohungsniveaus**

- **Low**: Geringe Bedrohung
- **Medium**: Mittlere Bedrohung
- **High**: Hohe Bedrohung
- **Critical**: Kritische Bedrohung

## 🚨 Response & Automatisierung

### **Automatische Response**

```python
# Konfiguration in threat_intelligence_config.py
RESPONSE_CONFIG = {
    'auto_block_high_confidence': True,
    'confidence_threshold_block': 0.8,
    'auto_quarantine': True,
    'quarantine_duration_hours': 24
}
```

### **Response-Playbooks**

Das System kann automatisch auf Bedrohungen reagieren:

1. **Automatische Blockierung** bei hoher Konfidenz
2. **Quarantäne** verdächtiger Systeme
3. **E-Mail-Benachrichtigungen** an Administratoren
4. **Logging** aller Response-Aktionen

## 📊 Berichterstattung

### **Automatische Berichte**

- **Tägliche Berichte** über erkannte Bedrohungen
- **Wöchentliche Zusammenfassungen** mit Trends
- **Monatliche Compliance-Berichte** für Audits

### **Export-Formate**

- **JSON** - Für API-Integration
- **CSV** - Für Excel-Analyse
- **PDF** - Für Präsentationen

### **Berichtsinhalte**

- **MITRE ATT&CK Matrix** mit erkannten Techniken
- **Bedrohungslage** über Zeit
- **Top-Bedrohungen** und Trends
- **Empfehlungen** für Verbesserungen

## 🔧 Konfiguration

### **Hauptkonfiguration**

```python
# config/threat_intelligence_config.py

# Threat Feeds aktivieren
THREAT_FEEDS_CONFIG = {
    'abuseipdb': {'enabled': True, 'api_key': '...'},
    'virustotal': {'enabled': True, 'api_key': '...'}
}

# MITRE-Update-Intervall
MITRE_CONFIG = {
    'auto_update': True,
    'update_interval_hours': 24
}

# Performance-Optimierung
PERFORMANCE_CONFIG = {
    'max_concurrent_queries': 10,
    'enable_query_caching': True
}
```

### **Umgebungsvariablen**

```bash
# .env Datei
ABUSEIPDB_API_KEY=dein_api_key_hier
VIRUSTOTAL_API_KEY=dein_api_key_hier
THREAT_INTELLIGENCE_DEBUG=false
```

## 🚨 Fehlerbehebung

### **Häufige Probleme**

#### **1. "Threat Intelligence nicht verfügbar"**

**Lösung:**
```bash
# Prüfe Abhängigkeiten
pip install -r requirements.txt

# Prüfe Konfiguration
python -c "from config.threat_intelligence_config import get_threat_intelligence_config; print(get_threat_intelligence_config())"
```

#### **2. "API-Key ungültig"**

**Lösung:**
```python
# Konfiguration prüfen
from config.threat_intelligence_config import validate_config

config = get_threat_intelligence_config()
is_valid, errors = validate_config(config)
print(f"Konfiguration gültig: {is_valid}")
print(f"Fehler: {errors}")
```

#### **3. "Rate Limit überschritten"**

**Lösung:**
```python
# Rate-Limits in der Konfiguration anpassen
THREAT_FEEDS_CONFIG = {
    'abuseipdb': {'rate_limit': 2000},  # Erhöhen
    'virustotal': {'rate_limit': 1000}  # Erhöhen
}
```

### **Debug-Modus aktivieren**

```python
# In der Konfiguration
INTELLIGENCE_CONFIG = {
    'enable_debug_logging': True,
    'log_level': 'DEBUG'
}
```

## 📈 Performance-Optimierung

### **Caching-Strategien**

- **Query-Caching** für wiederholte Abfragen
- **Intelligence-Caching** für bekannte Indikatoren
- **MITRE-Daten-Caching** für schnellen Zugriff

### **Datenbank-Optimierung**

- **Connection Pooling** für bessere Performance
- **Indexierung** für schnelle Abfragen
- **Automatische Bereinigung** alter Daten

### **Skalierung**

- **Asynchrone Verarbeitung** für hohe Lasten
- **Load Balancing** zwischen mehreren Instanzen
- **Distributed Caching** für große Umgebungen

## 🔮 Zukünftige Erweiterungen

### **Geplante Features**

- **Deep Learning** für bessere Bedrohungserkennung
- **Graph-basierte Analyse** für Angriffsketten
- **Real-time Threat Feeds** für aktuelle Bedrohungen
- **Machine Learning** für adaptive Erkennung

### **Integrationen**

- **SIEM-Systeme** (Splunk, QRadar, etc.)
- **SOAR-Plattformen** (Demisto, Phantom, etc.)
- **Cloud-Services** (AWS GuardDuty, Azure Sentinel)
- **Mobile Threat Defense** (MobileIron, Lookout)

## 📞 Support

### **Bei Problemen**

1. **Logs prüfen**: `logs/detection.log`
2. **Konfiguration validieren**: `python -c "from config.threat_intelligence_config import validate_config"`
3. **API testen**: `curl http://localhost:5001/health`
4. **Debug-Modus aktivieren**

### **Nützliche Befehle**

```bash
# Threat Intelligence Status prüfen
curl http://localhost:5001/api/feeds/status

# MITRE-Techniken abrufen
curl http://localhost:5001/api/mitre/techniques

# Konfiguration anzeigen
curl http://localhost:5001/api/config
```

---

**💡 Tipp**: Das Threat Intelligence System läuft automatisch mit NetzDefender AI und erfordert keine manuelle Konfiguration für die Grundfunktionalität!
