# 🛡️ NetzDefender AI - Admin Dashboard

Das Admin-Dashboard für die zentrale Überwachung und Verwaltung der NetzDefender AI Security Suite.

## 📋 Übersicht

Das Admin-Dashboard bietet eine zentrale Oberfläche zur Überwachung und Verwaltung aller NetzDefender AI Komponenten:

- Echtzeit-Überwachung von Live-, Trainings- und Testservern
- Zentralisierte Protokollierung und Ereignisanzeige
- Systemdiagnose und -statusüberwachung
- Benutzerfreundliche Weboberfläche

## 🚀 Schnellstart

### Voraussetzungen

- Python 3.8 oder höher
- pip (Python Package Installer)

### Installation

1. Repository klonen:
   ```bash
   git clone <repository-url>
   cd NetzDefender_AI_Security_Suite/04_Admin_Dashboard
   ```

2. Virtuelle Umgebung erstellen und aktivieren:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Abhängigkeiten installieren:
   ```bash
   pip install -r requirements.txt
   ```

4. Konfiguration anpassen:
   ```bash
   copy .env.example .env
   # Bearbeiten Sie die .env Datei nach Bedarf
   ```

### Starten des Dashboards

```bash
python app.py
```

Das Dashboard ist standardmäßig unter [http://localhost:5000](http://localhost:5000) erreichbar.

## 🛠 Konfiguration

Die Konfiguration erfolgt über die Datei `.env`. Eine Beispielkonfiguration finden Sie in `.env.example`.

Wichtige Einstellungen:

- `FLASK_HOST`: Hostadresse (Standard: `0.0.0.0`)
- `FLASK_PORT`: Port (Standard: `5000`)
- `FLASK_DEBUG`: Debug-Modus (Standard: `True`)
- `DATABASE_PATH`: Pfad zur SQLite-Datenbank
- `LOG_LEVEL`: Protokollierungslevel (DEBUG, INFO, WARNING, ERROR, CRITICAL)

## 📡 API-Endpunkte

- `GET /api/status` - Status des Dashboards
- `GET /api/servers` - Liste aller Server
- `GET /api/servers/<server_id>` - Details eines Servers
- `GET /api/events` - Letzte Ereignisse

## 📊 Funktionen

- **Server-Überwachung**: Echtzeit-Status aller Server
- **Ereignisprotokoll**: Zentrale Protokollierung aller Systemereignisse
- **Benutzeroberfläche**: Responsive Weboberfläche für Desktop und Mobile
- **API-Schnittstelle**: REST-API für die Integration in andere Systeme

## 📝 Lizenz

Dieses Projekt ist Teil der NetzDefender AI Security Suite. Alle Rechte vorbehalten.

## 📞 Kontakt

Bei Fragen oder Problemen wenden Sie sich bitte an den Support.
