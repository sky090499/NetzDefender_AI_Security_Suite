"""
Tests für den erweiterten Angriffsdetektor mit Mustern.
"""
import os
import sys
import unittest
from pathlib import Path
from datetime import datetime

# Füge das Hauptverzeichnis zum Python-Pfad hinzu
sys.path.insert(0, str(Path(__file__).parent.parent))

from detection.detector import AttackDetector

class TestAttackDetectorPatterns(unittest.TestCase):
    """Testfälle für die Mustererkennung des Angriffsdetektors."""
    
    @classmethod
    def setUpClass(cls):
        """Testumgebung einrichten."""
        # Konfiguration für den Detektor
        cls.config = {
            'debug_mode': True,
            'max_requests_per_minute': 100,
            'port_scan_threshold': 5,
            'ddos_threshold': 1000,
            'bruteforce_threshold': 5
        }
        
        # Initialisiere den Detektor
        cls.detector = AttackDetector(cls.config)
        
        # Testmuster
        cls.test_patterns = [
            # Port-Scan Muster
            {
                'type': 'port_scan',
                'ports': [22, 80, 443, 8080, 8443],
                'severity': 'medium',
                'description': 'Standard Port-Scan'
            },
            # DDoS Muster
            {
                'type': 'ddos',
                'packet_rate': 5000,
                'severity': 'high',
                'description': 'DDoS-Angriff mit hoher Paketrate'
            },
            # SQL-Injection Muster
            {
                'type': 'sql_injection',
                'indicators': ["' OR '1'='1", "DROP TABLE"],
                'severity': 'critical',
                'description': 'SQL-Injection Versuch'
            },
            # XSS Muster
            {
                'type': 'xss',
                'indicators': ["<script>", "javascript:", "onerror="],
                'severity': 'high',
                'description': 'Cross-Site Scripting Versuch'
            }
        ]
        
        # Lade die Muster in den Detektor
        cls.detector.attack_patterns = cls.test_patterns
    
    def test_port_scan_detection(self):
        """Testet die Erkennung von Port-Scans."""
        # Simuliere einen Port-Scan
        connection_data = {
            'ports': [22, 80, 443, 8080],  # 4 von 5 Ports stimmen überein
            'packet_rate': 10
        }
        
        result = self.detector.detect_attack('192.168.1.100', connection_data)
        self.assertIsNotNone(result, "Port-Scan sollte erkannt werden")
        self.assertEqual(result['type'], 'port_scan')
        self.assertGreaterEqual(result['confidence'], 0.7)
    
    def test_ddos_detection(self):
        """Testet die Erkennung von DDoS-Angriffen."""
        # Simuliere einen DDoS-Angriff
        connection_data = {
            'packet_rate': 10000,  # Deutlich über dem Schwellenwert
            'source_ips': [f'10.0.0.{i}' for i in range(20)]
        }
        
        result = self.detector.detect_attack('10.0.0.1', connection_data)
        self.assertIsNotNone(result, "DDoS sollte erkannt werden")
        self.assertEqual(result['type'], 'ddos')
    
    def test_sql_injection_detection(self):
        """Testet die Erkennung von SQL-Injection."""
        # Simuliere eine SQL-Injection
        connection_data = {
            'request_data': "username=' OR '1'='1' --",
            'request_method': 'POST',
            'path': '/login'
        }
        
        result = self.detector.detect_attack('192.168.1.100', connection_data)
        self.assertIsNotNone(result, "SQL-Injection sollte erkannt werden")
        self.assertEqual(result['type'], 'sql_injection')
    
    def test_xss_detection(self):
        """Testet die Erkennung von XSS-Angriffen."""
        # Simuliere einen XSS-Angriff
        connection_data = {
            'request_data': "<script>alert('XSS')</script>",
            'request_method': 'GET',
            'path': '/search?q='
        }
        
        result = self.detector.detect_attack('192.168.1.100', connection_data)
        self.assertIsNotNone(result, "XSS sollte erkannt werden")
        self.assertEqual(result['type'], 'xss')
    
    def test_bruteforce_detection(self):
        """Testet die Erkennung von Brute-Force-Angriffen."""
        # Simuliere einen Brute-Force-Angriff
        connection_data = {
            'failed_attempts': 10,  # Über dem Schwellenwert
            'username': 'admin',
            'timestamp': datetime.now().isoformat()
        }
        
        result = self.detector.detect_attack('192.168.1.100', connection_data)
        self.assertIsNotNone(result, "Brute-Force sollte erkannt werden")
        self.assertTrue(result['type'].startswith('bruteforce_'))

if __name__ == '__main__':
    unittest.main()
