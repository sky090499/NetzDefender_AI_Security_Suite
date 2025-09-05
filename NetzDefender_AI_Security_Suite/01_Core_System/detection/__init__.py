# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

from .detector import AttackDetector

# Globale Instanz des Angriffsdetektors
attack_detector = None

def init_detector(config):
    """Initialisiert den Angriffsdetektor.
    
    Args:
        config (dict): Konfigurationsparameter
    """
    global attack_detector
    attack_detector = AttackDetector(config)
    return attack_detector
