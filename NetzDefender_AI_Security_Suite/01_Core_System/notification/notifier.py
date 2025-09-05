# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import logging
from typing import Optional, Dict, Any

class Notifier:
    """Zentrale Klasse für Benachrichtigungen.
    
    Sendet Benachrichtigungen bei Sicherheitsereignissen.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialisiert den Notifier mit optionaler Konfiguration.
        
        Args:
            config: Konfigurationsdictionary (optional)
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Initialisiere Logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def notify_attack(self, ip_address: str, attack_type: str, details: str = "") -> None:
        """Sendet eine Benachrichtigung über einen erkannten Angriff.
        
        Args:
            ip_address: Die Quell-IP des Angriffs
            attack_type: Art des Angriffs (z.B. 'DDOS', 'PORT_SCAN')
            details: Zusätzliche Details zum Angriff
        """
        message = f"⚠️ ANGRIFF ERKANNT ⚠️\n" \
                 f"Typ: {attack_type}\n" \
                 f"IP: {ip_address}\n" \
                 f"Details: {details or 'Keine weiteren Details verfügbar'}"
        
        # Einfache Konsolenausgabe (später durch E-Mail/Telegram ersetzen)
        print("\n" + "="*50)
        print(message)
        print("="*50 + "\n")
        
        # Logge die Benachrichtigung
        self.logger.warning(
            "Angriff erkannt - Typ: %s, IP: %s, Details: %s",
            attack_type, ip_address, details
        )
    
    def notify_status(self, status: str, message: str) -> None:
        """Sendet eine Statusbenachrichtigung.
        
        Args:
            status: Statusmeldung (z.B. 'WARNUNG', 'INFO')
            message: Die eigentliche Nachricht
        """
        formatted = f"[{status}] {message}"
        print(formatted)
        self.logger.info(formatted)

# Globale Instanz für einfachen Zugriff
notifier = Notifier()
