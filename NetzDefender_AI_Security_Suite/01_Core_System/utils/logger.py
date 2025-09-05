# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import os
import sys
import logging
import io
from logging.handlers import RotatingFileHandler
from datetime import datetime

# Konstanten
LOG_DIR = "logs"
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
BACKUP_COUNT = 5

# Erstelle das Log-Verzeichnis, falls nicht vorhanden
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logger():
    """Konfiguriert den Logger mit RotatingFileHandler.
    
    Returns:
        logging.Logger: Konfigurierter Logger
    """
    # Erstelle einen neuen Logger
    logger = logging.getLogger('NetzDefender')
    logger.setLevel(logging.INFO)
    
    # Formatter für die Log-Einträge
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Rotating File Handler
    log_file = os.path.join(LOG_DIR, 'netzdefender.log')
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8',
        errors='replace'
    )
    file_handler.setFormatter(formatter)
    
    # Console Handler mit korrekter Kodierung
    if sys.platform.startswith('win'):
        # Für Windows: Verwende UTF-8 in der Konsole
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        console_handler = logging.StreamHandler(sys.stdout)
    else:
        console_handler = logging.StreamHandler()
    
    console_handler.setFormatter(formatter)
    
    # Handler hinzufügen
    if not logger.handlers:  # Vermeide doppelte Handler
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    
    return logger

# Globale Logger-Instanz
logger = setup_logger()

def log_event(event: str, level: str = 'INFO'):
    """Speichert ein Ereignis mit Zeitstempel in die Logdatei.
    
    Args:
        event (str): Die zu protokollierende Nachricht
        level (str): Log-Level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    try:
        level = level.upper()
        log_method = getattr(logger, level.lower(), logger.info)
        
        # Sicherstellen, dass die Nachricht ein String ist
        if not isinstance(event, str):
            event = str(event)
        
        # Kodiere die Nachricht in UTF-8 und ersetze ungültige Zeichen
        if isinstance(event, str):
            event = event.encode('utf-8', errors='replace').decode('utf-8')
            
        # Zeilenumbrüche und überflüssige Leerzeichen entfernen
        event = ' '.join(str(event).split())
        
        # Log-Eintrag schreiben
        log_method(event)
        
    except Exception as e:
        # Fallback-Logging bei Fehlern
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open('netzdefender_fallback.log', 'a', encoding='utf-8', errors='replace') as f:
                f.write(f'[{timestamp}] [LOGGER_ERROR] {str(e)} - Original Event: {event[:500]}\n')
        except:
            pass  # Letzter Ausweg: ignoriere den Fehler

def log_attack(ip: str, attack_type: str, details: str = ''):
    """Spezielle Funktion zum Protokollieren von Angriffen.
    
    Args:
        ip (str): Angreifer-IP
        attack_type (str): Art des Angriffs (z.B. 'SQL Injection', 'XSS')
        details (str, optional): Zusätzliche Details zum Angriff
    """
    try:
        log_entry = f"ANGRIFF ERKANNT - IP: {ip} - Typ: {attack_type}"
        if details:
            log_entry += f" - Details: {details}"
        log_event(log_entry, 'WARNING')
        
        # Zusätzlich in separate Angriffslogdatei schreiben
        attack_log = os.path.join(LOG_DIR, 'attacks.log')
        with open(attack_log, 'a', encoding='utf-8', errors='replace') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f'[{timestamp}] {ip} | {attack_type} | {details}\n')
            
    except Exception as e:
        log_event(f'Fehler beim Protokollieren des Angriffs: {str(e)}', 'ERROR')