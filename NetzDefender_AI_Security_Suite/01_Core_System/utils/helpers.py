# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import json
from datetime import datetime

LOG_FILE = "logs/attack_log.json"         # Log-Datei
BLACKLIST_FILE = "blacklist.txt"          # Blacklist-Datei

# Funktion: Angriff in Log-Datei speichern
def log_attack(attack_info):
    try:
        with open(LOG_FILE, "a") as log_file:
            json.dump(attack_info, log_file)   # Schreibt Angriff als JSON
            log_file.write("\n")               # Neue Zeile
        print("[+] Angriff wurde im Log gespeichert.")
    except Exception as e:
        print(f"[Fehler beim Loggen] {e}")

# Funktion: IP zur Blacklist hinzufügen
def add_ip_to_blacklist(ip):
    try:
        with open(BLACKLIST_FILE, "a") as bl:
            bl.write(ip + "\n")                # IP in Textdatei schreiben
        print("[+] IP zur Blacklist hinzugefügt.")
    except Exception as e:
        print(f"[Fehler bei Blacklist] {e}")