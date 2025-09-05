#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Startskript für die Advanced Security API
"""

import os
import sys
import json
import logging
from pathlib import Path
from api.advanced_security_api import AdvancedSecurityAPI

def load_config(config_path: str) -> dict:
    """Lädt die Konfiguration aus einer JSON-Datei."""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Fehler beim Laden der Konfiguration: {e}")
        sys.exit(1)

def setup_logging(log_config: dict):
    """Konfiguriert das Logging basierend auf der Konfiguration."""
    log_dir = Path(log_config.get('file', 'logs')).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=log_config.get('level', 'INFO'),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_config.get('file', 'logs/advanced_security_api.log')),
            logging.StreamHandler()
        ]
    )

def main():
    """Hauptfunktion zum Starten der API."""
    # Pfade
    base_dir = Path(__file__).parent
    config_path = base_dir / 'config' / 'advanced_security_config.json'
    
    # Konfiguration laden
    config = load_config(config_path)
    
    # Logging konfigurieren
    setup_logging(config.get('logging', {}))
    logger = logging.getLogger('advanced_security_api')
    
    try:
        # API initialisieren
        logger.info("Initialisiere Advanced Security API...")
        api = AdvancedSecurityAPI(config)
        
        # API starten
        api_config = config.get('api', {})
        api.run(
            host=api_config.get('host', '0.0.0.0'),
            port=api_config.get('port', 5005),
            debug=api_config.get('debug', False)
        )
    except Exception as e:
        logger.error(f"Fehler beim Starten der API: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
