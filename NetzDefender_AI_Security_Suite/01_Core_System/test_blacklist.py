import socket
import threading
import time
from detection.detector import AttackDetector
import os

# Konfiguration
TEST_IP = "192.168.1.100"
TEST_PORT = 8080

class MockNetworkMonitor:
    def __init__(self):
        self.connections = []
    
    def check_connection(self, ip, port):
        # Simuliere eine eingehende Verbindung
        print(f"\n[TEST] Prüfe Verbindung von {ip}:{port}")
        
        # Erstelle eine Test-Konfiguration
        config = {
            'max_requests_per_minute': 100,
            'attack_window_seconds': 60,
            'debug_mode': True
        }
        
        # Initialisiere den Detektor
        detector = AttackDetector(config)
        
        # Prüfe die IP gegen die Blacklist
        if detector.is_blacklisted(ip):
            print(f"[BLOCKED] Verbindung von {ip} blockiert (in Blacklist)")
            return False
        else:
            print(f"[ALLOWED] Verbindung von {ip} erlaubt")
            return True

def run_test():
    print("=== NetzDefender AI - Blacklist Test ===\n")
    
    # Erstelle eine Test-Blacklist, falls nicht vorhanden
    blacklist_file = "detection/blacklist_ips.txt"
    if not os.path.exists(blacklist_file):
        os.makedirs(os.path.dirname(blacklist_file), exist_ok=True)
        with open(blacklist_file, 'w') as f:
            f.write(f"{TEST_IP}\n")
    
    # Starte den Test
    monitor = MockNetworkMonitor()
    
    print(f"[INFO] Teste mit IP: {TEST_IP}")
    print("[INFO] Diese IP sollte blockiert werden")
    monitor.check_connection(TEST_IP, 12345)
    
    print("\n[INFO] Teste mit anderer IP: 10.0.0.1")
    print("[INFO] Diese Verbindung sollte erlaubt sein")
    monitor.check_connection("10.0.0.1", 12345)
    
    print("\n=== Test abgeschlossen ===")

if __name__ == "__main__":
    run_test()
