# 🛡️ NetzDefender AI Security Suite - System-Anforderungen & Installation

## 📋 **Vollständige Übersicht - Alles was du brauchst**

Diese Datei enthält **ALLE** Programme, Pakete und Anforderungen für das komplette NetzDefender AI Security Suite System.

---

## 🖥️ **1. BETRIEBSSYSTEM-ANFORDERUNGEN**

### **Unterstützte Betriebssysteme:**
```
✅ Windows 10 (64-bit) - Empfohlen für Desktop
✅ Windows 11 (64-bit) - Neueste Version
✅ Windows Server 2019 - Für Enterprise-Deployment
✅ Windows Server 2022 - Neueste Server-Version
✅ Ubuntu 20.04 LTS - Linux Alternative
✅ Ubuntu 22.04 LTS - Neueste LTS
✅ CentOS 8+ - Enterprise Linux
✅ RHEL 8+ - Red Hat Enterprise Linux
```

### **Hardware-Mindestanforderungen:**

**HOME Edition:**
- **CPU:** 2-Core Prozessor (Intel i3 oder AMD Ryzen 3)
- **RAM:** 2GB (4GB empfohlen)
- **Festplatte:** 1GB freier Speicher
- **Netzwerk:** Internet-Verbindung für Lizenz-Aktivierung

**BUSINESS Edition:**
- **CPU:** 4-Core Prozessor (Intel i5 oder AMD Ryzen 5)
- **RAM:** 4GB (8GB empfohlen)
- **Festplatte:** 5GB freier Speicher
- **Netzwerk:** Stabile Internet-Verbindung

**ENTERPRISE Edition:**
- **CPU:** 8-Core Prozessor (Intel i7/Xeon oder AMD Ryzen 7/EPYC)
- **RAM:** 8GB (16GB empfohlen)
- **Festplatte:** 20GB freier Speicher (SSD empfohlen)
- **Netzwerk:** Gigabit-Ethernet, Internet für Cloud-Features

---

## 🐍 **2. PYTHON-UMGEBUNG (KRITISCH)**

### **Python-Installation:**
```bash
# ERFORDERLICH: Python 3.8 oder höher
# EMPFOHLEN: Python 3.10 oder 3.11
```

### **Windows-Installation:**
```bash
# Option 1: Von python.org herunterladen
https://www.python.org/downloads/

# Option 2: Microsoft Store
# Suche nach "Python 3.11" im Microsoft Store

# Option 3: Chocolatey (falls installiert)
choco install python

# Option 4: Winget (Windows Package Manager)
winget install Python.Python.3.11
```

### **Linux-Installation:**
```bash
# Ubuntu/Debian:
sudo apt update
sudo apt install python3 python3-pip python3-venv

# CentOS/RHEL:
sudo dnf install python3 python3-pip

# Oder mit yum:
sudo yum install python3 python3-pip
```

### **Python-Verifikation:**
```bash
# Prüfe Python-Version:
python --version
# oder
python3 --version

# Prüfe pip:
pip --version
# oder
pip3 --version

# MUSS mindestens Python 3.8 anzeigen!
```

---

## 📦 **3. PYTHON-PAKETE (requirements.txt)**

### **Vollständige Paket-Liste:**

```bash
# === KERN-DEPENDENCIES (KRITISCH) ===
flask==2.3.3                    # Web Framework für APIs und Dashboard
requests==2.31.0                # HTTP-Requests für Server-Kommunikation
sqlite3                         # Datenbank (in Python enthalten)
threading                       # Multi-Threading (in Python enthalten)
json                            # JSON-Verarbeitung (in Python enthalten)
os                              # Betriebssystem-Interface (in Python enthalten)
sys                             # System-spezifische Parameter (in Python enthalten)
time                            # Zeit-Funktionen (in Python enthalten)

# === MACHINE LEARNING ===
scikit-learn==1.3.0             # ML-Algorithmen für Angriffserkennung
numpy==1.24.3                   # Numerische Berechnungen
pandas==2.0.3                   # Datenverarbeitung und -analyse
pickle                          # Modell-Serialisierung (in Python enthalten)
joblib==1.3.2                   # Effiziente Modell-Speicherung

# === SICHERHEIT & VERSCHLÜSSELUNG ===
cryptography==41.0.4            # Verschlüsselung für VPN/Backup/Modell-Transfer
hashlib                         # Hash-Funktionen (in Python enthalten)
uuid                            # Eindeutige IDs (in Python enthalten)
secrets                         # Sichere Zufallszahlen (in Python enthalten)
ssl                             # SSL/TLS Support (in Python enthalten)

# === NETZWERK & MONITORING ===
psutil==5.9.5                   # System- und Prozess-Monitoring
socket                          # Netzwerk-Kommunikation (in Python enthalten)
ipaddress                       # IP-Adress-Verarbeitung (in Python enthalten)
subprocess                      # Externe Prozesse (in Python enthalten)
platform                       # Plattform-Informationen (in Python enthalten)

# === SCHEDULING & AUTOMATION ===
schedule==1.2.0                 # Automatische Tasks und Cron-Jobs
datetime                        # Datum/Zeit-Funktionen (in Python enthalten)
signal                          # Signal-Handling (in Python enthalten)

# === WEB & API ===
flask-cors==4.0.0               # Cross-Origin Resource Sharing
jinja2==3.1.2                   # Template Engine für Web-Interface
werkzeug==2.3.7                 # WSGI Utilities

# === DATENBANK ===
sqlite3                         # SQLite Datenbank (in Python enthalten)

# === LOGGING & MONITORING ===
logging                         # Logging-System (in Python enthalten)

# === ENTERPRISE FEATURES (OPTIONAL) ===
boto3==1.28.57                  # AWS S3 für Cloud-Backup
azure-storage-blob==12.17.0     # Azure Blob Storage für Backup
paramiko==3.3.1                 # SSH/SFTP für Remote-Backup
ftplib                          # FTP-Client (in Python enthalten)
smtplib                         # E-Mail-Versand (in Python enthalten)
email                           # E-Mail-Verarbeitung (in Python enthalten)

# === KOMPRESSION & ARCHIVIERUNG ===
zipfile                         # ZIP-Archive (in Python enthalten)
shutil                          # Datei-Operationen (in Python enthalten)
tarfile                         # TAR-Archive (in Python enthalten)

# === ZUSÄTZLICHE UTILITIES ===
configparser==6.0.0             # Konfigurationsdateien
pathlib                         # Pfad-Operationen (in Python enthalten)
glob                            # Datei-Pattern-Matching (in Python enthalten)
re                              # Reguläre Ausdrücke (in Python enthalten)
```

### **Installation aller Pakete:**

**Automatisch (Empfohlen):**
```bash
# 1. In das Projektverzeichnis wechseln:
cd "NetzDefender_AI_Security_Suite"

# 2. Alle Pakete automatisch installieren:
pip install -r requirements.txt

# 3. Verifikation:
pip list
```

**Manuell (Schritt für Schritt):**
```bash
# Kern-Pakete (MINIMUM):
pip install flask requests scikit-learn numpy pandas cryptography psutil schedule flask-cors

# ML-Pakete:
pip install joblib

# Enterprise-Pakete (optional):
pip install boto3 azure-storage-blob paramiko

# Zusätzliche Utilities:
pip install configparser
```

**Mit Virtual Environment (Empfohlen für Entwicklung):**
```bash
# Virtual Environment erstellen:
python -m venv netzdefender_env

# Aktivieren:
# Windows:
netzdefender_env\Scripts\activate
# Linux:
source netzdefender_env/bin/activate

# Pakete installieren:
pip install -r requirements.txt
```

---

## 🔧 **4. ZUSÄTZLICHE SOFTWARE (OPTIONAL)**

### **Für VPN-Features (Enterprise Edition):**
```bash
# OpenVPN Server/Client:
# Windows: https://openvpn.net/community-downloads/
# Linux: sudo apt install openvpn

# OpenSSL (Zertifikat-Generierung):
# Windows: Meist bereits installiert, oder von https://slproweb.com/products/Win32OpenSSL.html
# Linux: sudo apt install openssl
```

### **Für erweiterte Backup-Features:**
```bash
# 7-Zip (erweiterte Kompression):
# Windows: https://www.7-zip.org/
# Linux: sudo apt install p7zip-full

# WinRAR (optional):
# Windows: https://www.winrar.de/
```

### **Für Entwicklung und Debugging:**
```bash
# Visual Studio Code (empfohlener Editor):
# https://code.visualstudio.com/

# Git (Versionskontrolle):
# Windows: https://git-scm.com/
# Linux: sudo apt install git

# Postman (API-Testing):
# https://www.postman.com/
```

---

## 🌐 **5. NETZWERK-ANFORDERUNGEN**

### **Firewall-Ports (müssen geöffnet sein):**
```bash
# Eingehende Verbindungen:
Port 5000 (TCP) - Admin Dashboard
Port 5001 (TCP) - Live Server API
Port 5002 (TCP) - Training Server API
Port 1194 (UDP) - VPN Server (Enterprise)

# Ausgehende Verbindungen:
Port 80 (TCP)   - HTTP (Updates, Lizenz-Validierung)
Port 443 (TCP)  - HTTPS (Sichere Verbindungen)
Port 25 (TCP)   - SMTP (E-Mail-Alerts)
Port 587 (TCP)  - SMTP TLS (Sichere E-Mails)
```

### **Windows Firewall-Regeln (automatisch):**
```bash
# Werden automatisch vom Installer erstellt:
netsh advfirewall firewall add rule name="NetzDefender AI Dashboard" dir=in action=allow protocol=TCP localport=5000
netsh advfirewall firewall add rule name="NetzDefender AI Live Server" dir=in action=allow protocol=TCP localport=5001
netsh advfirewall firewall add rule name="NetzDefender AI Training Server" dir=in action=allow protocol=TCP localport=5002
netsh advfirewall firewall add rule name="NetzDefender AI VPN" dir=in action=allow protocol=UDP localport=1194
```

### **Internet-Verbindung erforderlich für:**
- Lizenz-Aktivierung und -Validierung
- Software-Updates
- Cloud-Backup (Enterprise)
- E-Mail-Alerts
- Threat Intelligence Updates

---

## 💾 **6. DATENBANK (AUTOMATISCH)**

### **SQLite3 (bereits integriert):**
```bash
✅ Keine separate Installation erforderlich
✅ Automatische Datenbank-Erstellung beim ersten Start
✅ Dateien werden automatisch erstellt:
   - security.db (Hauptdatenbank)
   - licenses.db (Lizenz-Datenbank)
   - training.db (Training-Daten)
   - sync.db (Sync-Historie)
```

---

## 🌍 **7. WEB-BROWSER (FÜR DASHBOARD)**

### **Unterstützte Browser:**
```bash
✅ Google Chrome 90+ (Empfohlen)
✅ Microsoft Edge 90+
✅ Mozilla Firefox 88+
✅ Safari 14+ (macOS)
✅ Opera 76+

❌ Internet Explorer (nicht unterstützt)
❌ Sehr alte Browser-Versionen
```

### **Browser-Anforderungen:**
- JavaScript aktiviert
- Cookies aktiviert
- WebSocket-Support
- Local Storage Support

---

## ⚡ **8. SCHNELL-INSTALLATION (ALLES AUTOMATISCH)**

### **Option 1: Vollautomatische Installation**
```bash
# 1. Projekt herunterladen/klonen
# 2. Als Administrator ausführen:
.\08_Installation\Quick_Install.bat

# Das Script installiert automatisch:
# ✅ Python (falls nicht vorhanden)
# ✅ Alle Python-Pakete
# ✅ Firewall-Regeln
# ✅ Windows-Dienste
# ✅ Desktop-Verknüpfungen
# ✅ Startmenü-Einträge
```

### **Option 2: Manuelle Schnell-Installation**
```bash
# 1. Python 3.8+ installieren
# 2. Projekt-Verzeichnis öffnen
# 3. Dependencies installieren:
pip install -r requirements.txt

# 4. System starten:
python main.py

# 5. Dashboard öffnen:
http://localhost:5000
```

### **Option 3: Minimale Test-Installation**
```bash
# Nur zum Testen - Minimum-Pakete:
pip install flask requests scikit-learn numpy cryptography

# Starten:
python main.py
```

---

## 🏢 **9. EDITIONS-SPEZIFISCHE ANFORDERUNGEN**

### **HOME Edition (29€/Jahr):**
```bash
✅ Python 3.8+
✅ 2GB RAM (4GB empfohlen)
✅ 1GB Festplatte
✅ Internet für Lizenz-Aktivierung
✅ Basis Python-Pakete
```

### **BUSINESS Edition (199€/Monat):**
```bash
✅ Python 3.8+
✅ 4GB RAM (8GB empfohlen)
✅ 5GB Festplatte
✅ Internet für Updates
✅ E-Mail Server-Zugang (für Alerts)
✅ Alle Python-Pakete
✅ Multi-User Support
```

### **ENTERPRISE Edition (999€/Monat):**
```bash
✅ Python 3.8+
✅ 8GB RAM (16GB empfohlen)
✅ 20GB Festplatte (SSD empfohlen)
✅ Internet für Cloud-Features
✅ OpenVPN für VPN-Server
✅ AWS/Azure Account (für Cloud-Backup)
✅ Alle Python-Pakete + Enterprise-Pakete
✅ Multi-Server Deployment
✅ Priority Support
```

---

## 🔧 **10. TROUBLESHOOTING - HÄUFIGE PROBLEME**

### **Python nicht gefunden:**
```bash
# Problem: 'python' is not recognized as an internal or external command
# Lösung 1: Python zum PATH hinzufügen
# Lösung 2: Python über Microsoft Store installieren
# Lösung 3: python3 statt python verwenden
```

### **Pip-Pakete nicht installierbar:**
```bash
# Problem: pip install fehlgeschlagen
# Lösung 1: Pip updaten:
python -m pip install --upgrade pip

# Lösung 2: Mit User-Flag:
pip install --user [paket-name]

# Lösung 3: Mit Admin-Rechten ausführen
```

### **Firewall blockiert Verbindungen:**
```bash
# Problem: Dashboard nicht erreichbar
# Lösung: Firewall-Regel manuell hinzufügen:
netsh advfirewall firewall add rule name="NetzDefender AI" dir=in action=allow protocol=TCP localport=5000
```

### **Port bereits belegt:**
```bash
# Problem: Port 5000 already in use
# Lösung 1: Anderen Port in config.py konfigurieren
# Lösung 2: Anderen Prozess beenden:
netstat -ano | findstr :5000
taskkill /PID [PID-Nummer] /F
```

### **Lizenz-Aktivierung fehlgeschlagen:**
```bash
# Problem: License activation failed
# Lösung 1: Internet-Verbindung prüfen
# Lösung 2: Firewall für ausgehende Verbindungen konfigurieren
# Lösung 3: Offline-Aktivierung für Enterprise verwenden
```

### **ML-Modelle laden nicht:**
```bash
# Problem: Model file not found
# Lösung 1: Modell-Pfad in config.py prüfen
# Lösung 2: Modell-Dateien aus Backup wiederherstellen
# Lösung 3: Training-Server neu starten für Modell-Generierung
```

---

## 📋 **11. INSTALLATIONS-CHECKLISTE**

### **Vor der Installation:**
- [ ] Betriebssystem-Kompatibilität geprüft
- [ ] Hardware-Anforderungen erfüllt
- [ ] Internet-Verbindung verfügbar
- [ ] Administrator-Rechte vorhanden

### **Basis-Installation:**
- [ ] Python 3.8+ installiert und im PATH
- [ ] pip funktionsfähig
- [ ] Projekt heruntergeladen/entpackt
- [ ] requirements.txt vorhanden

### **Paket-Installation:**
- [ ] `pip install -r requirements.txt` erfolgreich
- [ ] Alle kritischen Pakete installiert
- [ ] Keine Fehler bei der Installation

### **System-Konfiguration:**
- [ ] Firewall-Regeln konfiguriert
- [ ] Ports verfügbar (5000, 5001, 5002)
- [ ] Lizenz-Schlüssel bereit (falls vorhanden)

### **Erster Start:**
- [ ] `python main.py` startet ohne Fehler
- [ ] Dashboard erreichbar: http://localhost:5000
- [ ] Lizenz aktiviert oder Testversion gestartet
- [ ] Basis-Funktionen getestet

### **Enterprise-Features (optional):**
- [ ] OpenVPN installiert (für VPN-Features)
- [ ] Cloud-Accounts konfiguriert (für Backup)
- [ ] E-Mail-Server konfiguriert (für Alerts)
- [ ] Multi-Server Setup (falls erforderlich)

---

## 🚀 **12. SCHNELLSTART-KOMMANDOS**

### **Komplette Installation in 3 Schritten:**
```bash
# 1. Python installieren (falls nicht vorhanden)
# Von python.org herunterladen und installieren

# 2. Projekt-Verzeichnis öffnen und Dependencies installieren:
cd "NetzDefender_AI_Security_Suite"
pip install -r requirements.txt

# 3. System starten:
python main.py

# Fertig! Dashboard: http://localhost:5000
```

### **Automatische Installation:**
```bash
# Als Administrator ausführen:
.\08_Installation\Quick_Install.bat

# Folge den Menü-Anweisungen
# Alles wird automatisch konfiguriert
```

### **Test-Installation (minimal):**
```bash
# Nur Basis-Pakete für schnellen Test:
pip install flask requests scikit-learn numpy cryptography
python main.py
```

---

## 📞 **13. SUPPORT & HILFE**

### **Bei Problemen:**
1. **Logs prüfen:** `logs/security.log` und `logs/installation.log`
2. **Konfiguration prüfen:** `09_Configuration/core_config.py`
3. **System-Status:** Dashboard → System Status
4. **Dokumentation:** `07_Documentation/` Ordner

### **Support-Kontakt:**
- **E-Mail:** support@netzdefender-ai.com
- **Dokumentation:** Alle Dateien im `07_Documentation/` Ordner
- **Code-Erklärungen:** Alle Dateien im `11_Code_Erklärungen/` Ordner

---

## ✅ **ZUSAMMENFASSUNG - DAS BRAUCHST DU:**

### **Absolut notwendig (Minimum):**
1. ✅ **Python 3.8+** (von python.org)
2. ✅ **pip install flask requests scikit-learn numpy cryptography**
3. ✅ **Windows 10+ oder Linux**
4. ✅ **2GB RAM, 1GB Festplatte**
5. ✅ **Internet-Verbindung**

### **Für volle Funktionalität:**
6. ✅ **pip install -r requirements.txt** (alle Pakete)
7. ✅ **Moderner Browser** (Chrome, Edge, Firefox)
8. ✅ **Firewall-Ports geöffnet** (5000, 5001, 5002)

### **Für Enterprise-Features:**
9. ✅ **OpenVPN** (VPN-Server)
10. ✅ **AWS/Azure Account** (Cloud-Backup)
11. ✅ **E-Mail-Server** (Alert-System)

**Mit Python + den Basis-Paketen läuft das komplette System bereits!** 🎉

---

*© 2025 Cedric Lauterbach - NetzDefender AI Security Suite*
*Alle Rechte vorbehalten - Kommerzielle Software*
