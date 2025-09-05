# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

from utils.logger import log_event

BLACKLIST_PATH = "blacklist.txt"

def simulate_attack_check(ip_address: str):
    """Simuliert die Erkennung eines Angriffs von einer bestimmten IP."""

    log_event(f"⚠️ Angriff erkannt von IP: {ip_address}")
    print(f"[SICHERHEIT] Angriff von {ip_address} erkannt – wird blockiert!")

    # IP zur Blacklist hinzufügen
    blacklist_ip(ip_address)

def blacklist_ip(ip_address: str):
    """Fügt eine IP zur Blacklist-Datei hinzu, wenn sie noch nicht vorhanden ist."""
    try:
        with open(BLACKLIST_PATH, "r") as f:
            blacklisted_ips = f.read().splitlines()
    except FileNotFoundError:
        blacklisted_ips = []

    if ip_address not in blacklisted_ips:
        with open(BLACKLIST_PATH, "a") as f:
            f.write(ip_address + "\n")
        log_event(f"🛡️ IP zur Blacklist hinzugefügt: {ip_address}")
    else:
        log_event(f"ℹ️ IP bereits auf der Blacklist: {ip_address}")






