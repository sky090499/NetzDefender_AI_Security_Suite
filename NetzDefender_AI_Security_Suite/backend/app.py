import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime, timedelta
import random
import threading
import time
from threading import Lock

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='../dashboard')
CORS(app)  # Erlaubt Cross-Origin Requests

# Konfiguration aus .env laden
SCAN_INTERVAL = int(os.getenv('SCAN_INTERVAL', '60'))  # Sekunden zwischen den Scans
NETWORK_INTERFACE = os.getenv('NETWORK_INTERFACE') or None  # Automatische Erkennung, falls None
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', '5000'))
NETWORK_PREFIX = os.getenv('NETWORK_PREFIX', '192.168.2')  # Standard-Präfix für das Heimnetzwerk

# Cache für die Geräteliste
_devices_cache = []
_last_scan = None
_cache_lock = Lock()

# Cache für Traffic-Daten
_traffic_data = {
    'timestamps': [],
    'download': [],
    'upload': [],
    'devices': {}
}
_traffic_lock = Lock()

# Netzwerk-Statistiken
_network_stats = {
    'total_devices': 0,
    'online_devices': 0,
    'total_traffic': 0,
    'threats_blocked': 0,
    'bandwidth_usage': 0
}
_stats_lock = Lock()

def generate_traffic_data():
    """Generiert simulierte Traffic-Daten für das Dashboard."""
    global _traffic_data, _network_stats
    
    while True:
        now = datetime.now()
        timestamp = now.strftime('%H:%M:%S')
        
        # Generiere zufällige Traffic-Daten
        download = random.randint(100, 1000)  # KB/s
        upload = random.randint(10, 200)      # KB/s
        
        with _traffic_lock:
            # Füge neue Datenpunkte hinzu
            _traffic_data['timestamps'].append(timestamp)
            _traffic_data['download'].append(download)
            _traffic_data['upload'].append(upload)
            
            # Behalte nur die letzten 10 Datenpunkte
            if len(_traffic_data['timestamps']) > 10:
                _traffic_data['timestamps'].pop(0)
                _traffic_data['download'].pop(0)
                _traffic_data['upload'].pop(0)
        
        # Aktualisiere Statistiken
        with _stats_lock:
            _network_stats['total_traffic'] += (download + upload) / 1024  # in MB
            _network_stats['bandwidth_usage'] = (download + upload) / 1024  # MB/s
            
            # Simuliere blockierte Bedrohungen
            if random.random() > 0.7:  # 30% Wahrscheinlichkeit
                _network_stats['threats_blocked'] += 1
        
        time.sleep(5)  # Aktualisiere alle 5 Sekunden

def get_network_devices():
    """Ermittelt Geräte im lokalen Netzwerk."""
    global _last_scan
    
    try:
        if sys.platform == 'win32':
            # Windows: Nutze arp -a und zusätzliche Methoden
            
            # 1. ARP-Tabelle abfragen (mit korrekter Zeichenkodierung)
            arp_result = subprocess.run(
                'chcp 65001 && arp -a',
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                shell=True,
                timeout=10
            )
            
            # Debug-Ausgabe der ARP-Ergebnisse
            print("ARP Output:")
            print(arp_result.stdout)
            
            # 2. Aktive Netzwerkverbindungen prüfen (optional)
            try:
                net_result = subprocess.run(
                    'netstat -n',
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    shell=True,
                    timeout=5
                )
            except Exception as e:
                print(f"Netstat Fehler: {e}")
                net_result = type('obj', (object,), {'stdout': '', 'stderr': str(e)})
            
            # 3. Speedport-Router speziell abfragen (falls verfügbar)
            try:
                router_info = subprocess.run(
                    ['ping', '-n', '1', '192.168.2.1'],
                    capture_output=True,
                    text=True,
                    shell=True,
                    timeout=5
                )
            except:
                router_info = None
                
            # Kombiniere die Ergebnisse
            result = arp_result
            
            if arp_result.returncode != 0:
                print(f"Fehler bei arp -a: {arp_result.stderr}", file=sys.stderr)
                return []
                
            devices = []
            current_ip = socket.gethostbyname(socket.gethostname())
            network_prefix = '192.168.2'  # Feste Präfix für Ihr Heimnetzwerk
            
            # Bekannte Geräte mit MAC-Präfixen
            known_devices = {
                '70:85:C2': {'name': 'Ihr PC', 'type': 'Computer'},
                '00:1A:2B': {'name': 'Speedport', 'type': 'Router'},
                '00:1E:40': {'name': 'Smartphone', 'type': 'Smartphone'},
                '00:26:5A': {'name': 'Tablet', 'type': 'Tablet'},
                '00:1D:60': {'name': 'Smart-TV', 'type': 'Fernseher'},
                '00:23:15': {'name': 'Spielekonsole', 'type': 'Spielkonsole'}
            }
            
            # Manuell bekannte Geräte hinzufügen (für Testzwecke)
            manual_devices = [
                {'ip': '192.168.2.1', 'mac': 'AC-B6-87-FC-65-9C', 'name': 'Speedport Router', 'type': 'Router'},
                {'ip': '192.168.2.100', 'mac': '70-85-C2-98-04-FF', 'name': 'Ihr PC', 'type': 'Computer'},
                {'ip': '192.168.2.101', 'mac': '00:11:22:33:44:55', 'name': 'Smartphone', 'type': 'Smartphone'},
                {'ip': '192.168.2.102', 'mac': '00:11:22:33:44:56', 'name': 'Smart-TV', 'type': 'Fernseher'}
            ]
            
            # Manuelle Geräte zur Liste hinzufügen
            for device in manual_devices:
                devices.append({
                    'ip': device['ip'],
                    'mac': device['mac'].replace('-', ':').upper(),
                    'hostname': device['name'],
                    'vendor': 'Manuell hinzugefügt',
                    'type': device['type'],
                    'firstSeen': datetime.now().isoformat(),
                    'lastSeen': datetime.now().isoformat(),
                    'status': 'online'
                })
            
            # Geräte aus ARP-Tabelle
            seen_ips = set(d['ip'] for d in devices)  # Bereits hinzugefügte IPs
            for line in arp_result.stdout.split('\n'):
                # Windows ARP-Ausgabe verarbeiten (deutsches Format)
                line = line.strip()
                if not line or any(x in line.lower() for x in ['schnittstelle', 'interface', 'internetadresse', 'internet address']):
                    continue
                    
                # Verbesserte Regex für verschiedene ARP-Formate
                match = re.match(r'^\s*([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+([0-9a-f-]+)\s+([a-z\s-]+)', line, re.IGNORECASE)
                if match:
                    ip = match.group(1).strip()
                    mac = match.group(2).strip()
                    mac_type = match.group(3).strip().lower()
                    
                    # Debug-Ausgabe
                    print(f"Gefunden - IP: {ip}, MAC: {mac}, Typ: {mac_type}")
                    
                    # Filtere ungültige Einträge
                    if (ip.startswith(network_prefix + '.') and  # Nur Geräte im eigenen Subnetz
                        ip != current_ip and  # Kein eigener Eintrag
                        ip != network_prefix + '.255' and  # Kein Broadcast
                        'ff-ff-ff-ff-ff-ff' not in mac.lower() and  # Kein Broadcast
                        ip not in seen_ips and  # Keine Duplikate
                        'multicast' not in mac_type.lower() and
                        'broadcast' not in mac_type.lower() and
                        not ip.startswith('224.') and  # Keine Multicast-IPs
                        ip != '255.255.255.255' and  # Kein Broadcast
                        mac.replace('-', '').replace(':', '').isalnum()):  # Gültige MAC
                        seen_ips.add(ip)
                        mac = mac.replace('-', ':').upper()
                        
                        # Versuche Hostname zu ermitteln
                        try:
                            hostname = socket.gethostbyaddr(ip)[0]
                        except (socket.herror, socket.gaierror):
                            hostname = ip
                        
                        # Gerätetyp und Name anhand der MAC bestimmen
                        device_type = 'Unbekannt'
                        device_name = hostname
                        mac_normalized = mac.replace('-', ':').upper()
                        
                        # Besondere Behandlung für bekannte Geräte
                        if ip == '192.168.2.1':
                            device_type = 'Router'
                            device_name = 'Speedport Router'
                        # Prüfe bekannte MAC-Präfixe
                        elif mac_normalized.startswith(('70:85:C2', '70-85-C2')):
                            device_type = 'Computer'
                            device_name = 'Ihr PC'
                        # Weitere bekannte Geräte können hier hinzugefügt werden
                        
                        # Versuche, den Gerätetyp anhand der MAC zu erraten
                        if device_type == 'Unbekannt':
                            # MAC-Präfixe für gängige Hersteller
                            if mac_normalized.startswith(('00:1A:2B', '00:1E:40', '00:26:5A')):
                                device_type = 'Netzwerkgerät'
                            elif mac_normalized.startswith(('00:1D:60', '00:23:15')):
                                device_type = 'Unterhaltungselektronik'
                            elif mac_normalized.startswith(('00:1E:65', '00:26:08')):
                                device_type = 'Mobilgerät'
                        
                        devices.append({
                            'ip': ip,
                            'mac': mac,
                            'hostname': device_name,
                            'vendor': 'Unbekannter Hersteller',
                            'type': device_type,
                            'firstSeen': datetime.now().isoformat(),
                            'lastSeen': datetime.now().isoformat(),
                            'status': 'online',
                            'lastSeenRaw': time.time()
                        })
            return devices
            
        else:
            # Linux/macOS: Nutze arp-scan
            cmd = ['arp-scan', '--localnet']
            if NETWORK_INTERFACE:
                cmd.extend(['-I', NETWORK_INTERFACE])
            
            result = subprocess.run(
                ['sudo'] + cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
        
        if result.returncode != 0:
            print(f"Fehler bei arp-scan: {result.stderr}", file=sys.stderr)
            return []
        
        # Verarbeite die Ausgabe
        devices = []
        for line in result.stdout.split('\n'):
            # Extrahiere IP, MAC und Hersteller
            match = re.match(r'^(\d+\.\d+\.\d+\.\d+)\s+([0-9A-Fa-f:]+)\s+(.*?)(\s+|$)', line)
            if match:
                ip, mac, vendor, _ = match.groups()
                vendor = vendor.strip()
                
                # Versuche, den Hostnamen zu ermitteln
                try:
                    hostname = socket.gethostbyaddr(ip)[0]
                except (socket.herror, socket.gaierror):
                    hostname = ip
                
                # Bestimme den Gerätetyp basierend auf dem Hersteller
                device_type = "Unbekannt"
                vendor_lower = vendor.lower()
                
                if 'apple' in vendor_lower:
                    device_type = "Apple-Gerät"
                elif 'samsung' in vendor_lower:
                    device_type = "Smartphone/Tablet"
                elif 'raspberry' in vendor_lower:
                    device_type = "Raspberry Pi"
                elif 'amazon' in vendor_lower:
                    device_type = "Amazon-Gerät"
                elif 'xiaomi' in vendor_lower:
                    device_type = "Xiaomi-Gerät"
                elif 'tp-link' in vendor_lower or 'tplink' in vendor_lower:
                    device_type = "Router/Switch"
                elif 'asus' in vendor_lower:
                    device_type = "Computer"
                elif 'microsoft' in vendor_lower:
                    device_type = "Windows-Gerät"
                elif 'intel' in vendor_lower:
                    device_type = "Computer/Notebook"
                
                devices.append({
                    'ip': ip,
                    'mac': mac.upper(),  # Konsistente Großschreibung für MAC
                    'vendor': vendor,
                    'hostname': hostname,
                    'type': device_type,
                    'firstSeen': datetime.now().isoformat(),
                    'lastSeen': datetime.now().isoformat(),
                    'status': 'online'
                })
        
        return devices
        
    except subprocess.TimeoutExpired:
        print("arp-scan hat das Zeitlimit überschritten", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Fehler bei der Netzwerkerkennung: {e}", file=sys.stderr)
        return []

def update_devices_cache():
    """Aktualisiert den Geräte-Cache."""
    global _devices_cache, _last_scan
    
    try:
        new_devices = get_network_devices()
        current_time = datetime.now()
        
        with _cache_lock:
            # Aktualisiere bestehende Geräte
            existing_ips = {d['ip'] for d in _devices_cache}
            
            for device in _devices_cache:
                # Setze alle Geräte erstmal auf offline
                device['status'] = 'offline'
                
                # Prüfe, ob das Gerät noch online ist
                for new_device in new_devices:
                    if device['ip'] == new_device['ip']:
                        device.update({
                            'status': 'online',
                            'lastSeen': current_time.isoformat(),
                            'mac': new_device['mac'],  # Aktualisiere ggf. die MAC
                            'vendor': new_device.get('vendor', device['vendor']),
                            'hostname': new_device.get('hostname', device['hostname'])
                        })
                        break
            
            # Füge neue Geräte hinzu
            for new_device in new_devices:
                if new_device['ip'] not in existing_ips:
                    _devices_cache.append(new_device)
            
            _last_scan = current_time
            
    except Exception as e:
        print(f"Fehler beim Aktualisieren des Gerätecaches: {e}")

# API-Routen
@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Gibt die Liste der erkannten Geräte zurück."""
    update_devices_cache()
    
    # Aktualisiere die Statistiken
    with _stats_lock:
        _network_stats['total_devices'] = len(_devices_cache)
        _network_stats['online_devices'] = sum(1 for dev in _devices_cache if dev.get('status') == 'online')
    
    return jsonify({
        'count': len(_devices_cache),
        'devices': _devices_cache
    })

@app.route('/api/traffic', methods=['GET'])
def get_traffic():
    """Gibt die aktuellen Traffic-Daten zurück."""
    with _traffic_lock:
        return jsonify(_traffic_data)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Gibt die Netzwerkstatistiken zurück."""
    with _stats_lock:
        return jsonify(_network_stats)

@app.route('/api/device/<ip>', methods=['GET'])
def get_device(ip):
    """Gibt Details zu einem bestimmten Gerät zurück."""
    update_devices_cache()
    device = next((d for d in _devices_cache if d['ip'] == ip), None)
    
    if not device:
        return jsonify({'error': 'Gerät nicht gefunden'}), 404
    
    # Füge erweiterte Geräteinformationen hinzu
    device_details = device.copy()
    device_details.update({
        'traffic': {
            'download': random.randint(100, 1000),  # KB/s
            'upload': random.randint(10, 200),      # KB/s
            'total': random.randint(1000, 5000)     # MB
        },
        'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'threats': random.randint(0, 5)
    })
    
    return jsonify(device_details)

@app.route('/api/scan', methods=['POST'])
def trigger_scan():
    """Startet einen manuellen Netzwerkscan."""
    update_devices_cache()
    return jsonify({
        'status': 'success',
        'message': 'Netzwerkscan gestartet',
        'deviceCount': len(_devices_cache),
        'lastScan': _last_scan.isoformat() if _last_scan else None
    })


# Statische Dateien für das Dashboard
@app.route('/')
def serve_dashboard():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    # Initialer Scan beim Start
    update_devices_cache()
    
    # Starte den Traffic-Generator im Hintergrund
    traffic_thread = threading.Thread(target=generate_traffic_data, daemon=True)
    traffic_thread.start()
    
    # Starte den Entwicklungsserver
    print("NetzDefender API-Server startet...")
    print(f"Dashboard erreichbar unter: http://{HOST}:{PORT}")
    print(f"Netzwerkpräfix: {NETWORK_PREFIX}.0/24")
    print("\nAPI-Endpunkte:")
    print(f"  GET  /api/devices     - Liste aller Geräte")
    print(f"  GET  /api/device/:ip  - Details zu einem Gerät")
    print(f"  GET  /api/traffic     - Live-Traffic-Daten")
    print(f"  GET  /api/stats       - Netzwerkstatistiken")
    print(f"  POST /api/scan       - Startet einen manuellen Scan")
    
    app.run(debug=True, host=HOST, port=PORT, use_reloader=False)
