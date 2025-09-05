# NetzDefender AI Security Dashboard

Ein einfaches, responsives Dashboard für die Überwachung der NetzDefender AI Security Suite.

## Funktionen

- **Übersicht**: Systemstatus und wichtige Metriken
- **Logs**: Anzeige von Systemprotokollen
- **Alerts**: Sicherheitswarnungen und Benachrichtigungen
- **Statistiken**: Grafische Auswertung von Angriffsdaten
- **Blacklist**: Verwaltung gesperrter IP-Adressen
- **Einstellungen**: Konfiguration des Dashboards

## Voraussetzungen

- Python 3.6 oder höher
- Internetverbindung (für CDN-Ressourcen)

## Installation

1. Wechseln Sie in das Dashboard-Verzeichnis:
   ```
   cd dashboard
   ```

2. Starten Sie den Server:
   ```
   python server.py
   ```

3. Das Dashboard sollte sich automatisch in Ihrem Standardbrowser öffnen. Falls nicht, rufen Sie folgende URL auf:
   ```
   http://localhost:8000
   ```

## API-Endpunkte

- `GET /api/status`: Gibt den aktuellen Systemstatus zurück

## Anpassungen

- Bearbeiten Sie die `index.html`-Datei, um das Aussehen des Dashboards anzupassen.
- Passen Sie `server.py` an, um echte Daten von Ihrer Sicherheitslösung einzubinden.

## Lizenz

© 2025 NetzDefender AI. Alle Rechte vorbehalten.
