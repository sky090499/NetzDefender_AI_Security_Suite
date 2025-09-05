# NetzDefender Backend

Dieses Backend bietet eine REST-API zur Erkennung von Geräten im lokalen Netzwerk und dient als Schnittstelle für das NetzDefender Dashboard.

## Voraussetzungen

- Python 3.8 oder höher
- `arp-scan` (für die Netzwerkerkennung)
- sudo-Rechte für die Ausführung von `arp-scan`

## Installation

1. Python-Abhängigkeiten installieren:
   ```bash
   pip install -r requirements.txt
   ```

2. `arp-scan` installieren:
   - **Ubuntu/Debian:**
     ```bash
     sudo apt update
     sudo apt install arp-scan
     ```
   - **Arch Linux:**
     ```bash
     sudo pacman -S arp-scan
     ```
   - **macOS (mit Homebrew):**
     ```bash
     brew install arp-scan
     ```

## Konfiguration

Erstellen Sie eine `.env`-Datei im Backend-Verzeichnis, um die Standardeinstellungen zu überschreiben:

```ini
FLASK_APP=app.py
FLASK_ENV=development
NETWORK_INTERFACE=eth0  # Optional: Netzwerkschnittstelle angeben
SCAN_INTERVAL=60       # Sekunden zwischen automatischen Scans
```

## Starten des Servers

```bash
# Im Produktionsmodus
python app.py

# Im Debug-Modus (mit automatischem Neuladen bei Änderungen)
FLASK_DEBUG=1 python app.py
```

Der Server startet standardmäßig auf `http://127.0.0.1:5000`.

## API-Endpunkte

- `GET /api/devices` - Gibt eine Liste aller bekannten Geräte zurück
- `POST /api/scan` - Startet einen manuellen Netzwerkscan
- `GET /api/device/<ip>` - Gibt Details zu einem bestimmten Gerät zurück

## Integration mit dem Dashboard

Das Dashboard kann die API unter der Basis-URL `http://localhost:5000/api` erreichen. Die Kommunikation erfolgt über CORS, sodass das Dashboard auch von einer anderen Domain aus auf die API zugreifen kann.

## Fehlerbehebung

- **Fehler: "arp-scan: command not found"**
  Stellen Sie sicher, dass `arp-scan` installiert ist und im PATH verfügbar ist.

- **Berechtigungsfehler bei arp-scan**
  Führen Sie das Skript mit Root-Rechten aus oder konfigurieren Sie sudo, damit `arp-scan` ohne Passwort ausgeführt werden kann:
  ```
  youruser ALL=(ALL) NOPASSWD: /usr/sbin/arp-scan
  ```

## Lizenz

[Ihre Lizenz hier]
