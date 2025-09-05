import sqlite3
import os
from pathlib import Path

# Datenbankpfad
DB_PATH = Path('instance/admin_dashboard.db')
SCHEMA_PATH = Path('schema.sql')

def init_db():
    """Initialisiert die Datenbank mit dem Schema"""
    # Lösche die bestehende Datenbank, falls vorhanden
    if DB_PATH.exists():
        os.remove(DB_PATH)
    
    # Erstelle das Verzeichnis, falls es nicht existiert
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Verbinde mit der Datenbank und füh das Schema aus
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    
    # Füge Testdaten ein
    cursor = conn.cursor()
    
    # Test-VLANs
    vlans = [
        (10, 'Management', 'Management-Netzwerk', '10.0.10.0/24', '10.0.10.1', '255.255.255.0', 1),
        (20, 'Daten', 'Daten-Netzwerk', '10.0.20.0/24', '10.0.20.1', '255.255.255.0', 0),
        (30, 'Gäste', 'Gäste-Netzwerk', '10.0.30.0/24', '10.0.30.1', '255.255.255.0', 1),
    ]
    
    cursor.executemany(
        'INSERT INTO vlans (vlan_id, name, description, ip_range, gateway, subnet_mask, is_isolated) '
        'VALUES (?, ?, ?, ?, ?, ?, ?)',
        vlans
    )
    
    # Test-Netzwerkzonen
    zones = [
        ('Intern', 'Interne Netzwerkzone', 10, '10.0.10.0/24', '10.0.10.1', '255.255.255.0', 1),
        ('DMZ', 'Demilitarisierte Zone', 20, '10.0.20.0/24', '10.0.20.1', '255.255.255.0', 1),
        ('Gast', 'Gäste-Netzwerk', 30, '10.0.30.0/24', '10.0.30.1', '255.255.255.0', 1),
    ]
    
    cursor.executemany(
        'INSERT INTO network_zones (name, description, vlan_id, ip_range, gateway, subnet_mask, is_active) '
        'VALUES (?, ?, ?, ?, ?, ?, ?)',
        zones
    )
    
    # Test-Firewall-Regeln
    rules = [
        ('Intern zu DMZ', 'Erlaube HTTP/HTTPS von Intern zu DMZ', 1, 2, 'tcp', '80,443', 'ALLOW', 100, 1),
        ('DMZ zu Internet', 'Erlaube HTTP/HTTPS von DMZ ins Internet', 2, None, 'tcp', '80,443', 'ALLOW', 200, 1),
        ('Gast zu Kein', 'Blockiere alle ausgehenden Verbindungen aus dem Gästenetz', 3, None, None, None, 'DENY', 1000, 1),
    ]
    
    cursor.executemany(
        'INSERT INTO firewall_rules (name, description, source_zone_id, dest_zone_id, protocol, port_range, action, priority, is_active) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        rules
    )
    
    # Änderungen speichern und Verbindung schließen
    conn.commit()
    conn.close()
    
    print(f"Datenbank wurde erfolgreich initialisiert: {DB_PATH}")

if __name__ == '__main__':
    init_db()
