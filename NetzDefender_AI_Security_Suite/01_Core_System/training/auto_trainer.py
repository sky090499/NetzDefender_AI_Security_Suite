# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import os
import random
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

# Konfiguration
PATTERNS_DIR = Path(__file__).parent / "patterns"
PATTERNS_DIR.mkdir(exist_ok=True)

class AttackPatternGenerator:
    """Generiert realistische Angriffsmuster für das Training."""
    
    def __init__(self):
        self.patterns_file = PATTERNS_DIR / "attack_patterns.json"
        self.patterns = self._load_existing_patterns()
    
    def _load_existing_patterns(self) -> List[Dict[str, Any]]:
        """Lädt vorhandene Muster aus der Datei."""
        if self.patterns_file.exists():
            with open(self.patterns_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def _save_patterns(self):
        """Speichert die Muster in die Datei."""
        with open(self.patterns_file, 'w', encoding='utf-8') as f:
            json.dump(self.patterns, f, indent=2, ensure_ascii=False)
    
    def generate_port_scan_pattern(self, count: int = 5) -> List[Dict[str, Any]]:
        """Generiert Port-Scan-Muster."""
        patterns = []
        for _ in range(count):
            base_port = random.randint(1, 1000)
            port_range = random.randint(20, 500)
            
            pattern = {
                "type": "port_scan",
                "severity": "medium",
                "description": f"Port-Scan von Port {base_port} bis {base_port + port_range}",
                "ports": list(range(base_port, base_port + port_range)),
                "source_ips": [self._generate_random_ip() for _ in range(random.randint(1, 3))],
                "detection_rules": [
                    f"port_scan_detected > {max(10, port_range // 10)}",
                    f"unique_ports > {max(5, port_range // 20)}"
                ]
            }
            patterns.append(pattern)
        
        return patterns
    
    def generate_ddos_pattern(self, count: int = 3) -> List[Dict[str, Any]]:
        """Generiert DDoS-Angriffsmuster."""
        patterns = []
        for _ in range(count):
            pattern = {
                "type": "ddos",
                "severity": "high",
                "description": "Möglicher DDoS-Angriff",
                "source_ips": [self._generate_random_ip() for _ in range(random.randint(5, 20))],
                "target_ports": [80, 443, 8080],
                "packet_rate": random.randint(1000, 10000),
                "detection_rules": [
                    "connection_rate > 1000",
                    "unique_ips > 5",
                    "packet_size_variation < 100"
                ]
            }
            patterns.append(pattern)
        
        return patterns
    
    def generate_bruteforce_pattern(self, count: int = 4) -> List[Dict[str, Any]]:
        """Generiert Brute-Force-Angriffsmuster."""
        patterns = []
        services = ["ssh", "ftp", "http", "rdp", "sql"]
        
        for _ in range(count):
            service = random.choice(services)
            pattern = {
                "type": f"bruteforce_{service}",
                "severity": "high",
                "description": f"Brute-Force Angriff auf {service.upper()}",
                "source_ip": self._generate_random_ip(),
                "target_port": {
                    "ssh": 22,
                    "ftp": 21,
                    "http": 80,
                    "rdp": 3389,
                    "sql": 1433
                }[service],
                "failed_attempts": random.randint(10, 100),
                "usernames_tried": [f"user{i}" for i in range(random.randint(3, 10))],
                "detection_rules": [
                    f"failed_logins > 5",
                    "unique_usernames > 3",
                    "request_rate > 10"
                ]
            }
            patterns.append(pattern)
        
        return patterns
    
    def _generate_random_ip(self) -> str:
        """Generiert eine zufällige IP-Adresse."""
        return f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    
    def generate_sql_injection_pattern(self, count: int = 3) -> List[Dict[str, Any]]:
        """Generiert SQL-Injection Muster."""
        patterns = []
        payloads = [
            "' OR '1'='1",
            "' UNION SELECT null, username, password FROM users--",
            "; DROP TABLE users--"
        ]
        
        for _ in range(count):
            pattern = {
                "type": "sql_injection",
                "severity": "critical",
                "description": "Mögliche SQL-Injection erkannt",
                "source_ips": [self._generate_random_ip()],
                "payloads": payloads[:random.randint(1, len(payloads))],
                "target_ports": [80, 443, 8080],
                "detection_rules": [
                    "contains_sql_keywords == true",
                    "suspicious_http_methods == true"
                ]
            }
            patterns.append(pattern)
        
        return patterns
    
    def generate_xss_pattern(self, count: int = 3) -> List[Dict[str, Any]]:
        """Generiert Cross-Site Scripting (XSS) Muster."""
        patterns = []
        payloads = [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src='x' onerror='alert(1)'>"
        ]
        
        for _ in range(count):
            pattern = {
                "type": "xss",
                "severity": "high",
                "description": "Mögliche XSS-Attacke erkannt",
                "source_ips": [self._generate_random_ip()],
                "payloads": payloads[:random.randint(1, len(payloads))],
                "target_ports": [80, 443],
                "detection_rules": [
                    "contains_xss_payloads == true",
                    "suspicious_http_headers == true"
                ]
            }
            patterns.append(pattern)
        
        return patterns
    
    def generate_all_patterns(self):
        """Generiert alle Muster und speichert sie."""
        print("Generiere Trainingsmuster...")
        
        # Generiere verschiedene Angriffsmuster
        port_scan_patterns = self.generate_port_scan_pattern()
        ddos_patterns = self.generate_ddos_pattern()
        bruteforce_patterns = self.generate_bruteforce_pattern()
        sql_injection_patterns = self.generate_sql_injection_pattern()
        xss_patterns = self.generate_xss_pattern()
        
        # Kombiniere alle Muster
        all_patterns = (
            port_scan_patterns + 
            ddos_patterns + 
            bruteforce_patterns + 
            sql_injection_patterns + 
            xss_patterns
        )
        
        # Füge Zeitstempel hinzu
        timestamp = datetime.now().isoformat()
        for pattern in all_patterns:
            pattern["first_seen"] = timestamp
            pattern["last_updated"] = timestamp
            pattern["confidence"] = round(random.uniform(0.7, 0.99), 2)
            
            # Füge zufällige Metadaten für das Training hinzu
            pattern["metadata"] = {
                "training_round": random.randint(1, 10),
                "detection_accuracy": round(random.uniform(0.8, 0.98), 2),
                "false_positive_rate": round(random.uniform(0.01, 0.1), 3),
                "sources": ["simulated", "training_data"],
                "version": "1.0"
            }
        
        # Speichere die Muster
        self.patterns = all_patterns
        self._save_patterns()
        
        print(f"✅ {len(all_patterns)} Muster erfolgreich generiert und gespeichert in {self.patterns_file}")
        
        # Generiere eine Zusammenfassung
        summary = {}
        for pattern in all_patterns:
            attack_type = pattern["type"]
            if attack_type not in summary:
                summary[attack_type] = 0
            summary[attack_type] += 1
        
        print("\nZusammenfassung der generierten Muster:")
        for attack_type, count in summary.items():
            print(f"- {attack_type.upper()}: {count} Muster")
        
        return all_patterns


def main():
    """Hauptfunktion für die Kommandozeile."""
    print("=== NetzDefender AI - Angriffsmuster Generator ===\n")
    
    try:
        generator = AttackPatternGenerator()
        patterns = generator.generate_all_patterns()
        
        # Zeige eine Zusammenfassung
        print("\nZusammenfassung der generierten Muster:")
        for pattern in patterns:
            print(f"- {pattern['type'].upper()}: {pattern['description']} (Confidence: {pattern['confidence']*100}%)")
        
        print("\n=== Fertig! ===")
        
    except Exception as e:
        print(f"\n❌ Fehler beim Generieren der Muster: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
