"""
🛡️ NetzDefender AI - Admin Dashboard Konfiguration
🔒 Zentrale Konfigurationsdatei für das Admin-Dashboard
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Lade Umgebungsvariablen aus .env Datei, falls vorhanden
import os
print(f"Current working directory: {os.getcwd()}")
env_path = Path(__file__).parent / '.env'
print(f"Looking for .env file at: {env_path.absolute()}")
if env_path.exists():
    print(".env file found, loading environment variables...")
    load_dotenv(dotenv_path=env_path, override=True)
    print(f"Loaded DATABASE_PATH: {os.getenv('DATABASE_PATH')}")
else:
    print("No .env file found at the expected location")

# Basisverzeichnis
BASE_DIR = Path(__file__).parent

# Datenbank-Konfiguration
class DatabaseConfig:
    # Pfad zur SQLite-Datenbank
    PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'instance' / 'admin_dashboard.db'))
    # Maximale Anzahl an Datenbankverbindungen
    POOL_SIZE = int(os.getenv('DATABASE_POOL_SIZE', '5'))
    # Timeout für Datenbankoperationen in Sekunden
    TIMEOUT = int(os.getenv('DATABASE_TIMEOUT', '30'))

# Server-Konfiguration
class ServerConfig:
    # Host und Port für den Flask-Server
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', '5000'))
    # Debug-Modus (sollte in Produktion auf False gesetzt werden)
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    # Geheimer Schlüssel für Flask-Sessions
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-ersetzen-in-produktion')

# Sicherheitseinstellungen
class SecurityConfig:
    # Aktiviert/Deaktiviert CORS
    ENABLE_CORS = os.getenv('ENABLE_CORS', 'True').lower() in ('true', '1', 't')
    # Liste der erlaubten CORS-Origins (kommagetrennt)
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5000').split(',')
    # API-Schlüssel für die Authentifizierung
    API_KEYS = {
        'live': os.getenv('LIVE_API_KEY', 'live-api-key-ersetzen'),
        'training': os.getenv('TRAINING_API_KEY', 'training-api-key-ersetzen'),
        'test': os.getenv('TEST_API_KEY', 'test-api-key-ersetzen')
    }

# Server-Überwachung
class MonitoringConfig:
    # Intervall für die Server-Überprüfung in Sekunden
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '60'))
    # Timeout für Server-Anfragen in Sekunden
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '10'))
    # Maximale Anzahl von Protokolleinträgen
    MAX_LOG_ENTRIES = int(os.getenv('MAX_LOG_ENTRIES', '1000'))

# Protokollierung
class LoggingConfig:
    # Pfad zur Log-Datei
    LOG_FILE = os.getenv('LOG_FILE', str(BASE_DIR / 'logs' / 'admin_dashboard.log'))
    # Log-Level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    # Maximale Größe der Log-Datei in Bytes
    MAX_BYTES = int(os.getenv('LOG_MAX_BYTES', '10485760'))  # 10 MB
    # Anzahl der aufzubewahrenden Backup-Dateien
    BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', '5'))

# Konfiguration der Server-Instanzen
SERVERS = {
    "live": {
        "name": "Live Server",
        "host": os.getenv('LIVE_SERVER_HOST', 'live.netzdefender-ai.com'),
        "port": int(os.getenv('LIVE_SERVER_PORT', '5001')),
        "api_key": os.getenv('LIVE_API_KEY', ''),
        "status": "unknown",
        "last_check": None
    },
    "training": {
        "name": "Training Server",
        "host": os.getenv('TRAINING_SERVER_HOST', 'training.netzdefender-ai.com'),
        "port": int(os.getenv('TRAINING_SERVER_PORT', '5002')),
        "api_key": os.getenv('TRAINING_API_KEY', ''),
        "status": "unknown",
        "last_check": None
    },
    "test": {
        "name": "Test Server",
        "host": os.getenv('TEST_SERVER_HOST', 'test.netzdefender-ai.com'),
        "port": int(os.getenv('TEST_SERVER_PORT', '5003')),
        "api_key": os.getenv('TEST_API_KEY', ''),
        "status": "unknown",
        "last_check": None
    }
}
