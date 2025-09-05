#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Einstiegspunkt für die Advanced Security API
"""

import os
import sys
import json
import logging
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Jetzt können wir die lokalen Module importieren
from api.advanced_security_api import AdvancedSecurityAPI

def main():
    """Hauptfunktion zum Starten der API."""
    # Konfiguration
    config = {
        'upload_folder': 'uploads',
        'zero_day_protection': {
            'enabled': True,
            'score_threshold': 70,
            'whitelist': [],
            'blacklist': [],
            'sensitivity': 'high'
        },
        'behavioral_analysis': {
            'enabled': True,
            'model_path': 'models/behavioral_model.joblib',
            'scaler_path': 'models/behavioral_scaler.joblib',
            'anomaly_threshold': 0.0,  # Erhöhte Empfindlichkeit für Anomalieerkennung
            'auto_train': True,
            'training_interval_hours': 24
        },
        'sandbox': {
            'enabled': True,
            'sandbox_dir': 'sandbox',
            'timeout_seconds': 30,
            'max_file_size_mb': 50,
            'auto_cleanup': True
        },
        'threat_intelligence': {
            'enabled': True,
            'sources': ['virustotal', 'alienvault'],
            'update_interval': 3600
        },
        'api': {
            'host': '0.0.0.0',
            'port': 5005,
            'debug': True
        },
        'logging': {
            'level': 'INFO',
            'file': 'logs/advanced_security_api.log'
        }
    }
    
    # Logging konfigurieren
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/advanced_security_api.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger('advanced_security')
    
    try:
        # API initialisieren
        logger.info("Initialisiere Advanced Security API...")
        api = AdvancedSecurityAPI(config)
        
        # API starten
        api_config = config.get('api', {})
        logger.info(f"Starte API auf {api_config.get('host')}:{api_config.get('port')}")
        api.run(
            host=api_config.get('host'),
            port=api_config.get('port'),
            debug=api_config.get('debug', False)
        )
    except Exception as e:
        logger.error(f"Fehler beim Starten der API: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
