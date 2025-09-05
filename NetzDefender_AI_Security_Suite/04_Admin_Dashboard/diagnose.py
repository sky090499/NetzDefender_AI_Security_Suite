from flask import Flask, render_template_string, jsonify
import os
import sys
import socket
import platform
import psutil
import netifaces
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')

# Debug-Informationen
HOSTNAME = socket.gethostname()
IP_ADDRESS = socket.gethostbyname(HOSTNAME)
PORT = 8080

def get_network_info():
    """Sammelt Netzwerkinformationen"""
    interfaces = netifaces.interfaces()
    net_info = {}
    
    for iface in interfaces:
        try:
            # IPv4 Adressen
            addrs = netifaces.ifaddresses(iface)
            if netifaces.AF_INET in addrs:
                net_info[iface] = {
                    'ipv4': addrs[netifaces.AF_INET][0].get('addr', 'N/A'),
                    'netmask': addrs[netifaces.AF_INET][0].get('netmask', 'N/A'),
                    'broadcast': addrs[netifaces.AF_INET][0].get('broadcast', 'N/A'),
                    'status': 'Aktiv' if psutil.net_if_stats()[iface].isup else 'Inaktiv',
                    'speed': f"{psutil.net_if_stats()[iface].speed}Mbps" if psutil.net_if_stats()[iface].speed > 0 else 'N/A'
                }
        except Exception as e:
            net_info[iface] = {'error': str(e)}
    
    return net_info

@app.route('/')
def index():
    # 1. Systeminformationen sammeln
    net_info = get_network_info()
    connections = []
    
    try:
        # Aktive Netzwerkverbindungen
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                connections.append({
                    'local': f"{conn.laddr.ip}:{conn.laddr.port}",
                    'remote': f"{conn.raddr[0]}:{conn.raddr[1]}" if conn.raddr else 'N/A',
                    'status': conn.status,
                    'pid': conn.pid or 'N/A'
                })
    except Exception as e:
        connections = [{'error': str(e)}]
    
    # Systeminformationen
    html_vars = {
        'system': {
            'os': f"{platform.system()} {platform.release()}",
            'hostname': HOSTNAME,
            'python': sys.version.split('\n')[0],
            'zeit': datetime.now().strftime('%d.%m.%Y %H:%M:%S')
        },
        'netzwerk': {
            'interfaces': net_info,
            'connections': connections[:20],  # Zeige nur die ersten 20 Verbindungen
            'io_counters': psutil.net_io_counters()._asdict()
        },
        'sicherheit': {
            'firewall': 'Aktiv' if os.name == 'nt' and os.system('netsh advfirewall show allprofiles | find "Aktiv"') == 0 else 'Inaktiv',
            'aktuelle_ports': [conn.laddr.port for conn in psutil.net_connections() if conn.status == 'LISTEN']
        }
    }

    # HTML-Template für die Anzeige
    template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Netzwerk-Sicherheitsüberwachung</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .card { border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin-bottom: 20px; }
            .interface { margin-bottom: 10px; padding: 10px; background: #f9f9f9; border-radius: 3px; }
            .connection { font-family: monospace; margin: 5px 0; }
            .security-alert { color: red; font-weight: bold; }
            h1, h2 { color: #333; }
        </style>
    </head>
    <body>
        <h1>Netzwerk-Sicherheitsüberwachung</h1>
        
        <div class="card">
            <h2>Systeminformationen</h2>
            <p><strong>Betriebssystem:</strong> {{ system.os }}</p>
            <p><strong>Hostname:</strong> {{ system.hostname }}</p>
            <p><strong>Python Version:</strong> {{ system.python }}</p>
            <p><strong>Aktuelle Zeit:</strong> {{ system.zeit }}</p>
        </div>
        
        <div class="card">
            <h2>Netzwerkschnittstellen</h2>
            {% for iface, data in netzwerk.interfaces.items() %}
            <div class="interface">
                <h3>{{ iface }} ({{ data.status }})</h3>
                <p>IPv4: {{ data.ipv4 }}</p>
                <p>Netmask: {{ data.netmask }}</p>
                <p>Broadcast: {{ data.broadcast }}</p>
                <p>Geschwindigkeit: {{ data.speed }}</p>
            </div>
            {% endfor %}
            
            <h3>Netzwerkstatistik</h3>
            <p>Gesendet: {{ "%.2f"|format(netzwerk.io_counters.bytes_sent/1024/1024) }} MB</p>
            <p>Empfangen: {{ "%.2f"|format(netzwerk.io_counters.bytes_recv/1024/1024) }} MB</p>
        </div>
        
        <div class="card">
            <h2>Aktive Verbindungen</h2>
            {% for conn in netzwerk.connections %}
            <div class="connection">
                {{ conn.local }} → {{ conn.remote }} ({{ conn.status }}) 
                {% if conn.pid != 'N/A' %}[PID: {{ conn.pid }}]{% endif %}
            </div>
            {% endfor %}
        </div>
        
        <div class="card">
            <h2>Sicherheitsstatus</h2>
            <p><strong>Firewall:</strong> {{ sicherheit.firewall }}</p>
            <p><strong>Offene Ports:</strong> {{ sicherheit.aktuelle_ports|join(', ') }}</p>
            {% if 22 in sicherheit.aktuelle_ports %}
            <p class="security-alert">WARNUNG: SSH-Port (22) ist geöffnet!</p>
            {% endif %}
            {% if 3389 in sicherheit.aktuelle_ports %}
            <p class="security-alert">WARNUNG: RDP-Port (3389) ist geöffnet!</p>
            {% endif %}
        </div>
    </body>
    </html>
    """
    
    return render_template_string(template, **html_vars)

if __name__ == '__main__':
    # Installiere fehlende Abhängigkeiten
    try:
        import netifaces
        import psutil
    except ImportError:
        print("Installiere erforderliche Abhängigkeiten...")
        os.system('pip install netifaces psutil')
        print("Bitte starten Sie das Skript erneut.")
        sys.exit(1)
    
    print("\n=== STARTE NETZWERK-SICHERHEITS-ÜBERWACHUNG ===")
    print(f"Lokaler Zugriff:  http://127.0.0.1:{PORT}")
    print(f"Netzwerkzugriff: http://{IP_ADDRESS}:{PORT}")
    print("Drücken Sie Strg+C zum Beenden")
    print("=" * 50 + "\n")
    
    try:
        app.run(host='0.0.0.0', port=PORT, debug=True)
    except Exception as e:
        print(f"Fehler beim Starten des Servers: {e}")
        print("Mögliche Ursachen:")
        print("1. Ein anderer Dienst verwendet bereits Port 8080")
        print("2. Keine Berechtigung, den Port zu öffnen")
        print("3. Firewall blockiert den Zugriff")
        sys.exit(1)
