# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import time
import threading
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

# Konfiguration
DEFAULT_TRAINING_INTERVAL = 3600  # 1 Stunde in Sekunden
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

class TrainingService:
    """
    Service zum automatisierten Training und Aktualisieren von Angriffsmustern.
    """
    
    def __init__(self, detector, config: Optional[dict] = None):
        """
        Initialisiert den Training-Service.
        
        Args:
            detector: Instanz des Angriffsdetektors
            config: Konfigurationsparameter
        """
        self.detector = detector
        self.config = config or {}
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.logger = self._setup_logging()
        
        # Lade Konfiguration
        self.training_interval = self.config.get('training_interval', DEFAULT_TRAINING_INTERVAL)
        self.auto_update = self.config.get('auto_update', True)
        
        # Initialisiere den Auto-Trainer
        from training.auto_trainer import AttackPatternGenerator
        self.trainer = AttackPatternGenerator()
    
    def _setup_logging(self):
        """Konfiguriert das Logging für den Training-Service."""
        logger = logging.getLogger('TrainingService')
        logger.setLevel(logging.INFO)
        
        # Erstelle einen Handler für die Konsolenausgabe
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)
        
        # Definiere das Format für die Ausgabe
        formatter = logging.Formatter(LOG_FORMAT)
        console.setFormatter(formatter)
        
        # Füge den Handler zum Logger hinzu
        if not logger.handlers:
            logger.addHandler(console)
        
        return logger
    
    def generate_training_data(self):
        """Generiert neue Trainingsdaten und aktualisiert den Detektor."""
        try:
            self.logger.info("Starte Training mit neuen Angriffsmustern...")
            
            # Generiere neue Muster
            new_patterns = self.trainer.generate_all_patterns()
            
            # Aktualisiere den Detektor
            if hasattr(self.detector, 'refresh_attack_patterns'):
                self.detector.refresh_attack_patterns()
                self.logger.info(f"Detektor mit {len(new_patterns)} neuen Mustern aktualisiert")
            else:
                self.logger.warning("Detektor unterstützt keine automatische Aktualisierung")
            
            return new_patterns
            
        except Exception as e:
            self.logger.error(f"Fehler beim Generieren der Trainingsdaten: {e}")
            return []
    
    def start(self):
        """Startet den automatisierten Training-Service."""
        if self.running:
            self.logger.warning("Training-Service läuft bereits")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        self.logger.info("Training-Service gestartet")
    
    def stop(self):
        """Stoppt den Training-Service."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.logger.info("Training-Service gestoppt")
    
    def _run(self):
        """Hauptschleife des Training-Services."""
        last_run = datetime.min
        
        while self.running:
            try:
                now = datetime.now()
                
                # Prüfe, ob es Zeit für das nächste Training ist
                if (now - last_run).total_seconds() >= self.training_interval:
                    self.generate_training_data()
                    last_run = now
                    
                    # Protokolliere das nächste geplante Training
                    next_run = now + timedelta(seconds=self.training_interval)
                    self.logger.info(f"Nächstes Training um {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Warte eine Minute bis zur nächsten Prüfung
                time.sleep(60)
                
            except Exception as e:
                self.logger.error(f"Fehler im Training-Service: {e}")
                time.sleep(60)  # Warte bei Fehlern eine Minute
    
    def run_once(self):
        """Führt einmalig ein Training durch."""
        return self.generate_training_data()


def create_training_service(detector, config: Optional[dict] = None):
    """
    Factory-Funktion zum Erstellen eines Training-Services.
    
    Args:
        detector: Instanz des Angriffsdetektors
        config: Optionale Konfiguration
        
    Returns:
        TrainingService: Konfigurierter Training-Service
    """
    return TrainingService(detector, config or {})
