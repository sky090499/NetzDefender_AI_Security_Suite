# 🚀 NetzDefender AI - Schnell-Referenz

## ⚡ Sofort-Start

### 1. System starten:
```batch
cd NetzDefender_AI_Security_Suite\08_Installation
START_NETZDEFENDER_ORGANIZED.bat
```

### 2. Edition wählen:
- **1** = HOME (29€/Jahr, 10 Geräte)
- **2** = BUSINESS (199€/Monat, 1.000 Geräte)  
- **3** = ENTERPRISE (1.999€/Monat, unbegrenzt)

### 3. Modus wählen:
- **1** = Live (Produktions-Schutz)
- **2** = Training (KI lernt)
- **3** = Test (Modell-Test)
- **4** = Hybrid (Live + Training)
- **5** = Offline (Lokal)

---

## 📁 Wichtige Ordner

| Ordner | Zweck | Wichtige Dateien |
|--------|-------|------------------|
| `01_Core_System/` | Basis-System | `main.py`, `requirements.txt` |
| `02_Commercial_Editions/` | HOME/BUSINESS/ENTERPRISE | `config/settings.py` |
| `03_Multi_Server_AI/` | Live/Training/Test Server | `*_server_enhanced.py` |
| `04_Admin_Dashboard/` | Zentrale Verwaltung | `admin_dashboard_api.py` |
| `05_Desktop_Apps/` | Desktop-Anwendungen | `install.bat`, `build.bat` |
| `06_Licensing_System/` | Lizenz-Management | `license_manager.py` |
| `07_Documentation/` | Alle Anleitungen | `VOLLSTÄNDIGE_ANLEITUNG.md` |
| `08_Installation/` | Start-Skripte | `START_NETZDEFENDER_ORGANIZED.bat` |
| `09_Configuration/` | Alle Configs | `*_config.py` |
| `10_Resources/` | Projekt-Infos | `project_structure.txt` |

---

## 🔧 Wichtige Befehle

### System-Verwaltung:
```batch
# Alle Editionen installieren
Quick_Install.bat

# System starten
START_NETZDEFENDER_ORGANIZED.bat

# Desktop-App bauen
cd 05_Desktop_Apps\Core_Desktop_App
build.bat
```

### Server-Verwaltung:
```batch
# Live Server starten
cd 03_Multi_Server_AI
python live_server_enhanced.py

# Training Server starten
python training_server_enhanced.py

# Admin Dashboard starten
cd 04_Admin_Dashboard
python admin_dashboard_api.py
```

### Lizenz-Verwaltung:
```python
# Lizenz aktivieren
python license_manager.py --activate LIZENZ-SCHLÜSSEL

# Lizenz-Status prüfen
python license_manager.py --status
```

---

## 🌐 Wichtige URLs

| Service | URL | Zweck |
|---------|-----|-------|
| Admin Dashboard | `http://localhost:8080/admin` | Zentrale Verwaltung |
| Live Server API | `http://localhost:5000/api` | Produktions-API |
| Training Server | `http://localhost:5001/api` | Training-API |
| Web Dashboard | `http://localhost:3000` | Benutzer-Interface |

---

## 🔑 API-Endpunkte

### Live Server:
```http
GET  /api/status           # Server-Status
POST /api/detect           # Angriff prüfen
GET  /api/model/info       # Modell-Info
POST /api/model/update     # Modell updaten
```

### Training Server:
```http
POST /api/training/start   # Training starten
GET  /api/training/status  # Training-Status
POST /api/data/filter      # Daten filtern
```

### Admin Dashboard:
```http
GET  /api/servers          # Alle Server-Status
POST /api/servers/restart  # Server neustarten
GET  /api/alerts           # Aktive Alerts
POST /api/sync/force       # Sync erzwingen
```

---

## ⚠️ Troubleshooting

### Problem: Python nicht gefunden
```batch
# Lösung: Python installieren von python.org
# "Add to PATH" aktivieren
```

### Problem: Port belegt
```python
# In config ändern:
SERVER_PORT = 8081  # Statt 8080
```

### Problem: Lizenz ungültig
```batch
# Neue Lizenz aktivieren:
python license_manager.py --activate NEUER-SCHLÜSSEL
```

### Problem: Modell lädt nicht
```batch
# Modell-Cache löschen:
del models\*.pkl
# System neustarten
```

---

## 📊 Log-Dateien

| Log-Typ | Pfad | Inhalt |
|---------|------|--------|
| System | `01_Core_System\logs\system.log` | Allgemeine Logs |
| Angriffe | `01_Core_System\logs\attack_log.json` | Erkannte Angriffe |
| Live Server | `03_Multi_Server_AI\logs\live_server.log` | Live Server Events |
| Training | `03_Multi_Server_AI\logs\training_server.log` | Training Events |
| Dashboard | `04_Admin_Dashboard\logs\dashboard.log` | Dashboard Events |

---

## 🛡️ Sicherheits-Checkliste

- ✅ Firewall konfiguriert
- ✅ Starke Passwörter gesetzt
- ✅ Updates aktiviert
- ✅ Backups konfiguriert
- ✅ Logs überwacht
- ✅ VPN aktiviert (Enterprise)
- ✅ Lizenz gültig

---

## 📞 Support-Kontakte

| Edition | Support | Kontakt |
|---------|---------|---------|
| HOME | Community | forum@netzdefender.ai |
| BUSINESS | Business | business@netzdefender.ai |
| ENTERPRISE | 24/7 Premium | +49 (0) 800 999 8888 |

---

## 🔄 Wartungs-Schedule

| Frequenz | Aufgaben |
|----------|----------|
| **Täglich** | Logs prüfen, Backups checken |
| **Wöchentlich** | Updates installieren, Performance prüfen |
| **Monatlich** | Sicherheits-Audit, Kapazitäts-Planung |

---

*Für die vollständige Anleitung siehe: `07_Documentation\VOLLSTÄNDIGE_ANLEITUNG.md`*
