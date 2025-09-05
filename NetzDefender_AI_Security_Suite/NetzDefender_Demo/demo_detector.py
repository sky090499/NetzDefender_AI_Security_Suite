import re
import random
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any, Union

# Logger für Debugging und Fehlerprotokollierung
logger = logging.getLogger(__name__)

class DemoDetector:
    def __init__(self):
        """Initialisiert den DemoDetector mit vordefinierten Angriffserkennungsregeln."""
        # Zufallszahlengenerator für reproduzierbare Tests
        self.rng = random.Random(42)  # Fester Seed für Reproduzierbarkeit
        
        # Erweiterte Regeln für verschiedene Angriffstypen mit Gewichtungen
        self.rules: Dict[str, List[Tuple[str, float]]] = {
            'SQL Injection': [
                (r"([';]+\s*(?:--|#|%23|/\*)|(?:union|select|insert|delete|drop|update|exec|xp_cmdshell)\s+[a-z])", 0.95),
                (r"([';]+\s*(?:or|and)\s+['\d\s=]|1=1|1=0)", 0.8),
                (r"(?:select\s+.*?\s+from\s+\w+\s+where\s+[^;]+;?\s*$)", 0.85),
                (r"(?:union\s+(?:all|distinct)?\s*\()?\s*select\b", 0.9),
                (r"(?:sleep\s*\(|benchmark\s*\(|waitfor\s+delay)", 0.9)
            ],
            'XSS': [
                (r"<script\b[^>]*>([\s\S]*?)</script>", 0.95),
                (r"(on\w+\s*=|javascript:)", 0.85),
                (r"<[\s\S]*?\s(?:src|href|data)\s*=\s*[\"']?javascript:", 0.9),
                (r"<[^>]+\s(?:on\w+)=\s*[\"'][^\"']*[\"']", 0.88),
                (r"(?:document\.|window\.|eval\(|setTimeout\(|setInterval\(|alert\(\)", 0.9)
            ],
            'Path Traversal': [
                (r"(?:\.\./|\.\\){2,}", 0.9),
                (r"/(?:(?:etc|var|usr|home|windows|winnt|system32)/[\w.\-~]*)+", 0.85),
                (r"(?:/|\\)(?:\.{2,}|~)[/\\]", 0.8),
                (r"(?:/|\\)(?:etc/passwd|boot\.ini|win\.ini|autoexec\.bat)", 0.95)
            ],
            'Command Injection': [
                (r"[;&|]\s*(?:ls|dir|cat|rm|del|wget|curl|bash|sh|python|perl|ruby|php)\b", 0.95),
                (r"`[^`]+`|\$\([^)]+\)", 0.9),
                (r"(?:\|\s*\w+\s*=|\|\s*\w+\s*;|\|\s*\w+\s*$)", 0.85)
            ],
            'File Inclusion': [
                (r"(?:file|php|expect|zip|data):(?:/{2,4})?[^\s]+", 0.9),
                (r"(?:/\w+)*\.(?:php|txt|log|ini|conf|cfg|xml|json|yaml|yml)(?:\?[^\s]*)?", 0.8),
                (r"(?:/\w+)*\.(?:php[0-9]?|phtml|phps|phar|inc)", 0.85)
            ],
            'SSRF': [
                (r"(?:https?|ftp|file|gopher|data|tftp|ldap|dict):(?:/{2,4})?[^\s]+", 0.85),
                (r"(?:localhost|127\.0\.0\.1|0\.0\.0\.0|::1|::)", 0.8),
                (r"(?:169\.254\.\d+\.\d+|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(?:1[6-9]|2[0-9]|3[01])\.\d+\.\d+)", 0.75)
            ],
            'XXE': [
                (r"<!ENTITY\s+\w+\s+SYSTEM\s*=\s*[\"'](?:file|http|ftp|php):", 0.95),
                (r"<!\[CDATA\[.*?<\!\[.*?\]\]", 0.85),
                (r"<!DOCTYPE\s+[^>]+\s*\[\s*<!ENTITY", 0.9)
            ],
            'Deserialization': [
                (r"(?:\{\s*\"@type\"\s*:\s*\"[^\"]*(?:Object|Runtime|Process|Invoker|InvokerTransformer)\")|(?:\$\{[^}]*\})", 0.95),
                (r"(?:\{\s*\"@class\"\s*:|\{\s*\"object\"\s*:)", 0.85),
                (r"(?:\{\s*\"[^\"]*\"\s*:\s*\{\s*\"\$ref\"\s*:)", 0.8)
            ],
            'NoSQL Injection': [
                (r"(?:\$where|\$ne|\$gt|\$lt|\$in|\$nin|\$regex|\$exists|\$type)\\s*:", 0.9),
                (r"(?:\{\s*\$where\s*:)|(?:\{\s*\$regex\s*:)", 0.85),
                (r"(?:\{\s*\$ne\s*:)|(?:\{\s*\$gt\s*:)", 0.8)
            ]
        }
        
        # IP-Pool für realistischere Simulationen
        self.ip_pool = [
            '192.168.1.' + str(i) for i in range(1, 255)
        ] + [
            '10.0.0.' + str(i) for i in range(1, 255)
        ]
        
        # User-Agent-Liste für realistischere Simulationen
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (iPad; CPU OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 Edg/91.0.864.59',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 YaBrowser/21.6.0.615 Yowser/2.5 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36 RuxitSynthetic/1.0 v14067448404 t8149713645107443496',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:78.0) Gecko/20100101 Firefox/78.0',
            'python-requests/2.25.1',
            'curl/7.68.0',
            'Wget/1.20.3 (linux-gnu)'
        ]
        
        # Initialisiere Statistiken
        self.stats = {
            'total_requests': 0,
            'attacks_detected': 0,
            'attack_types': {},
            'last_attack': None,
            'top_attacker_ips': {}
        }
        
        # Zufallsgenerator für realistischere Demo-Daten
        self.rng = random.Random()
        self.rng.seed(datetime.now().timestamp())
        
        # IP-Pool für realistischere Demo
        self.ip_pool = [f"192.168.1.{i}" for i in range(1, 50)]
        self.ip_pool.extend([f"10.0.0.{i}" for i in range(1, 20)])
        self.ip_pool.extend([f"172.16.0.{i}" for i in range(1, 20)])
        
        # User-Agent-Pool für realistischere Anfragen
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
            'curl/7.68.0',
            'python-requests/2.25.1'
        ]

    def get_random_ip(self) -> str:
        """Gibt eine zufällige IP aus dem IP-Pool zurück."""
        return self.rng.choice(self.ip_pool)
    
    def get_random_user_agent(self) -> str:
        """Gibt einen zufälligen User-Agent zurück."""
        return self.rng.choice(self.user_agents)
    
    def _update_stats(self, attack_type: str, ip: str = None) -> None:
        """Aktualisiert die Angriffsstatistiken."""
        self.stats['total_requests'] += 1
        
        if attack_type != 'normal':
            self.stats['attacks_detected'] += 1
            self.stats['attack_types'][attack_type] = self.stats['attack_types'].get(attack_type, 0) + 1
            self.stats['last_attack'] = datetime.now().isoformat()
            
            if ip:
                if ip in self.stats['top_attacker_ips']:
                    self.stats['top_attacker_ips'][ip] += 1
                else:
                    self.stats['top_attacker_ips'][ip] = 1
    
    def detect_attack(self, path: str, payload: str, ip: str = None, user_agent: str = None, method: str = 'GET') -> dict:
        """
        Analysiert eine Anfrage auf mögliche Angriffe.
        
        Args:
            path: Der angeforderte Pfad
            payload: Die Anfragedaten (Query-Parameter oder Body)
            ip: Die IP des Anfragenden (optional)
            user_agent: Der User-Agent des Clients (optional)
            method: Die HTTP-Methode (GET, POST, etc.)
            
        Returns:
            Ein Dictionary mit den Ergebnissen der Analyse
        """
        # Initialisiere das Ergebnis-Objekt
        result = {
            'is_attack': False,
            'severity': 0.0,
            'type': 'normal',
            'details': {},
            'timestamp': datetime.now().isoformat(),
            'ip': ip or self.get_random_ip(),
            'user_agent': user_agent or self.get_random_user_agent(),
            'method': method,
            'path': path,
            'confidence': 0.0
        }
        
        # Prüfe auf ungültige Eingaben
        if not payload or not isinstance(payload, str):
            self._update_stats('normal', result['ip'])
            return result
            
        # Normalisiere die Eingabe für die Analyse
        payload_lower = payload.lower()
        
        # Analysiere die Anfrage auf verschiedene Angriffsmuster
        attack_findings = []
        
        for rule_type, patterns in self.rules.items():
            for pattern, base_severity in patterns:
                try:
                    matches = re.finditer(pattern, payload_lower, re.IGNORECASE | re.MULTILINE)
                    for match in matches:
                        # Erhöhe den Schweregrad für mehrfache Treffer desselben Musters
                        severity = min(1.0, base_severity + (0.05 * len(attack_findings)))
                        
                        attack_findings.append({
                            'type': rule_type,
                            'severity': severity,
                            'pattern': pattern,
                            'match': match.group(0),
                            'position': match.start()
                        })
                except Exception as e:
                    # Bei Fehlern im Regex einfach überspringen
                    continue
        
        # Bewerte die gefundenen Angriffe
        if attack_findings:
            # Sortiere nach Schweregrad (absteigend)
            attack_findings.sort(key=lambda x: x['severity'], reverse=True)
            
            # Nehme den schwerwiegendsten Angriff
            main_attack = attack_findings[0]
            
            # Berechne das Gesamtvertrauen basierend auf der Anzahl der gefundenen Muster
            confidence = min(1.0, 0.3 + (len(attack_findings) * 0.1))
            
            result.update({
                'is_attack': True,
                'type': main_attack['type'],
                'severity': main_attack['severity'],
                'confidence': confidence,
                'details': {
                    'findings': attack_findings,
                    'total_findings': len(attack_findings)
                }
            })
        
        # Aktualisiere die Statistiken
        self._update_stats(result['type'], result['ip'])
        
        return result
    
    def get_attack_statistics(self) -> dict:
        """Gibt die aktuellen Angriffsstatistiken zurück."""
        return self.stats
        
    def generate_simulation_data(self, count: int = 10) -> list:
        """
        Generiert simulierte Angriffsdaten für Demo-Zwecke.
        
        Args:
            count: Anzahl der zu generierenden Angriffe
            
        Returns:
            Liste von simulierten Angriffsdaten
        """
        simulation_data = []
        attack_patterns = [
            {"path": "/login.php", "payload": "' OR '1'='1", "type": "SQL Injection"},
            {"path": "/search", "payload": "<script>alert('XSS')</script>", "type": "XSS"},
            {"path": "/admin", "payload": "../../../etc/passwd", "type": "Path Traversal"},
            {"path": "/api/data", "payload": "1; DROP TABLE users", "type": "SQL Injection"},
            {"path": "/admin/exec", "payload": "|cat /etc/passwd", "type": "Command Injection"},
            {"path": "/include.php", "payload": "http://evil.com/shell.php", "type": "File Inclusion"},
            {"path": "/api/fetch", "payload": "http://internal-server:8080/admin", "type": "SSRF"}
        ]
        
        methods = ['GET', 'POST', 'PUT', 'DELETE']
        
        for _ in range(count):
            attack = self.rng.choice(attack_patterns)
            ip = self.get_random_ip()
            user_agent = self.get_random_user_agent()
            method = self.rng.choice(methods)
            
            # Füge zufällige Parameter hinzu, um die Anfrage realistischer zu machen
            if self.rng.random() > 0.5:
                attack['path'] += f"?param={self.rng.randint(1, 1000)}"
            
            # Simuliere die Anfrage und erhalte das Ergebnis
            result = self.detect_attack(
                path=attack['path'],
                payload=attack['payload'],
                ip=ip,
                user_agent=user_agent,
                method=method
            )
            
            simulation_data.append(result)
        
        return simulation_data
