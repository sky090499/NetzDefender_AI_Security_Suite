"""
Integrationstest für das Training-System.
"""
import unittest
import time
import json
from pathlib import Path
from unittest.mock import MagicMock

# Füge das Hauptverzeichnis zum Python-Pfad hinzu
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from training.auto_trainer import AttackPatternGenerator
from training.training_service import TrainingService
from detection.detector import AttackDetector

class TestTrainingIntegration(unittest.TestCase):
    """Testfälle für die Integration des Training-Systems."""
    
    @classmethod
    def setUpClass(cls):
        """Testumgebung einrichten."""
        # Testkonfiguration
        cls.config = {
            'debug_mode': True,
            'training_interval': 60,  # 1 Minute für Tests
            'auto_update': True
        }
        
        # Initialisiere den Detektor
        cls.detector = AttackDetector({
            'max_requests_per_minute': 100,
            'port_scan_threshold': 5,
            'ddos_threshold': 1000
        })
        
        # Initialisiere den Trainer
        cls.trainer = AttackPatternGenerator()
        
    def test_auto_trainer_generation(self):
        """Testet die Muster-Generierung des Auto-Trainers."""
        # Generiere Muster
        patterns = self.trainer.generate_all_patterns()
        
        # Überprüfe die generierten Muster
        self.assertGreater(len(patterns), 0, "Es sollten Muster generiert werden")
        
        # Überprüfe die Struktur der Muster
        for pattern in patterns:
            self.assertIn('type', pattern)
            self.assertIn('severity', pattern)
            self.assertIn('description', pattern)
            self.assertIn('confidence', pattern)
    
    def test_training_service_initialization(self):
        """Testet die Initialisierung des Training-Services."""
        service = TrainingService(self.detector, self.config)
        self.assertIsNotNone(service)
        self.assertTrue(hasattr(service, 'start'))
        self.assertTrue(hasattr(service, 'stop'))
    
    def test_training_cycle(self):
        """Testet einen kompletten Trainingszyklus."""
        # Mocke den Detektor
        mock_detector = MagicMock()
        mock_detector.refresh_attack_patterns = MagicMock()
        
        # Initialisiere den Service mit Mock
        service = TrainingService(mock_detector, self.config)
        
        # Führe einen Trainingszyklus durch
        patterns = service.run_once()
        
        # Überprüfe die Ergebnisse
        self.assertGreater(len(patterns), 0, "Es sollten Muster generiert werden")
        mock_detector.refresh_attack_patterns.assert_called_once()
    
    def test_detector_integration(self):
        """Testet die Integration mit dem Detektor."""
        # Speichere die ursprüngliche Anzahl der Muster
        original_pattern_count = len(getattr(self.detector, 'attack_patterns', []))
        
        # Erstelle und starte den Service
        service = TrainingService(self.detector, self.config)
        service.run_once()
        
        # Überprüfe, ob neue Muster geladen wurden
        new_pattern_count = len(self.detector.attack_patterns)
        self.assertGreater(new_pattern_count, original_pattern_count, 
                          "Der Detektor sollte neue Muster haben")
    
    def test_attack_detection_after_training(self):
        """Testet die Angriffserkennung nach dem Training."""
        # Erstelle einen Testangriff (SQL-Injection)
        test_attack = {
            'request_data': "SELECT * FROM users WHERE username='admin' OR '1'='1'",
            'request_method': 'POST',
            'path': '/login'
        }
        
        # Führe das Training durch
        service = TrainingService(self.detector, self.config)
        service.run_once()
        
        # Teste die Erkennung
        result = self.detector.detect_attack('192.168.1.100', test_attack)
        self.assertIsNotNone(result, "SQL-Injection sollte erkannt werden")
        self.assertEqual(result['type'], 'sql_injection')

if __name__ == '__main__':
    unittest.main()
