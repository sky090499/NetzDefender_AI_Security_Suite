import subprocess
import re
import json
import time
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
# Erweiterte CORS-Konfiguration
CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Cache für Gerätedaten
devices_cache = []
last_scan_time = 0
SCAN_INTERVAL = 300  # 5 Minuten zwischen Scans

def get_network_interfaces():
    """Ermittelt verfügbare Netzwerkschnittstellen"""
    try:
        # Für Windows: ipconfig
        result = subprocess.run(['ipconfig'], capture_output=True, text=True)
        interfaces = []
        current_iface = None
        
        for line in result.stdout.split('\n'):
            # Suche nach Schnittstellennamen
            if 'Ethernet-Adapter' in line or 'Drahtlos-LAN-Adapter' in line:
                current_iface = line.split(' ')[-1].strip(':')
            # Suche nach IPv4-Adresse
            elif 'IPv4-Adresse' in line and current_iface:
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                if ip_match:
                    ip = ip_match.group(1)
                    # Nehme nur private IP-Adressen
                    if ip.startswith(('192.168.', '10.', '172.')):
                        interfaces.append({
                            'name': current_iface,
                            'ip': ip,
                            'network': ip.rsplit('.', 1)[0] + '.0/24'  # /24 Netzwerk annehmen
                        })
        return interfaces
    except Exception as e:
        print(f"Fehler beim Ermitteln der Netzwerkschnittstellen: {e}")
        return []

def scan_network():
    """Führt einen Netzwerkscan mit PowerShell durch und gibt die Geräte zurück"""
    global devices_cache, last_scan_time
    
    # Nur scannen, wenn das letzte Ergebnis älter als SCAN_INTERVAL ist
    current_time = time.time()
    if current_time - last_scan_time < SCAN_INTERVAL and devices_cache:
        return devices_cache
    
    try:
        # Führe das PowerShell-Skript aus
        result = subprocess.run(
            ['powershell', '-ExecutionPolicy', 'Bypass', '-File', 'scan_network.ps1'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        # Debug-Ausgabe
        print("PowerShell-Ausgabe:")
        print(result.stdout)
        
        # Versuche, die JSON-Datei zu lesen
        json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'network_devices.json')
        if os.path.exists(json_path):
            try:
                with open(json_path, 'r', encoding='utf-8-sig') as f:  # utf-8-sig für mögliche BOM-Markierung
                    content = f.read().strip()
                    if not content:
                        print("Warnung: Die Datei ist leer")
                        devices_data = []
                    else:
                        devices_data = json.loads(content)
                        if not isinstance(devices_data, list):
                            devices_data = [devices_data]
            except json.JSONDecodeError as e:
                print(f"Fehler beim Lesen der JSON-Datei: {e}\nInhalt der Datei: {content}" if 'content' in locals() else "Fehler beim Lesen der JSON-Datei")
                devices_data = []
                
            devices = []
            for device in devices_data:
                devices.append({
                    'ip': device.get('IP', ''),
                    'mac': device.get('MAC', '').upper(),
                    'vendor': 'Unbekannt',  # Könnte durch eine MAC-Vendor-DB erweitert werden
                    'hostname': f"Gerät-{len(devices) + 1}",
                    'status': str(device.get('Status', 'online')).lower(),
                    'last_seen': device.get('LastSeen', time.strftime('%Y-%m-%d %H:%M:%S'))
                })
        
        # Füge den Standard-Gateway hinzu (falls nicht bereits vorhanden)
        try:
            result = subprocess.run(
                ['powershell', '-Command', '(Get-NetRoute -DestinationPrefix "0.0.0.0/0").NextHop'],
                capture_output=True,
                text=True
            )
            gateway_ip = result.stdout.strip()
            
            if gateway_ip and not any(d['ip'] == gateway_ip for d in devices):
                devices.append({
                    'ip': gateway_ip,
                    'mac': '00:00:00:00:00:00',
                    'vendor': 'Router/Gateway',
                    'hostname': 'Router',
                    'status': 'online',
                    'last_seen': time.strftime('%Y-%m-%d %H:%M:%S')
                })
        except Exception as e:
            print(f"Fehler beim Ermitteln des Gateways: {e}")
        
        # Aktualisiere den Cache
        devices_cache = devices
        last_scan_time = current_time
        return devices
        
    except Exception as e:
        print(f"Fehler beim Scannen des Netzwerks: {e}")
        return devices_cache or []

@app.route('/api/devices', methods=['GET'])
def get_devices():
    devices = scan_network()
    return jsonify(devices)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    devices = scan_network()
    return jsonify({
        'total_devices': len(devices),
        'online_devices': len([d for d in devices if d['status'] == 'online']),
        'total_traffic': 0,  # Wird später implementiert
        'threats_blocked': 0,  # Wird später implementiert
        'bandwidth_usage': 0  # Wird später implementiert
    })

@app.route('/api/traffic', methods=['GET'])
def get_traffic():
    # Beispiel-Daten für den Traffic-Graphen
    return jsonify({
        'labels': ['1m', '45s', '30s', '15s', 'Now'],
        'download': [88, 95, 110, 98, 125],
        'upload': [45, 55, 60, 52, 75]
    })

if __name__ == '__main__':
    # Initialen Scan durchführen
    scan_network()
    # Server starten
    app.run(port=5000, debug=True)
