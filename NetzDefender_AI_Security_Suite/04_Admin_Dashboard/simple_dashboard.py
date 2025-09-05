from flask import Flask, render_template_string
import socket
import os

app = Flask(__name__)

# Einfache HTML-Vorlage
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>NetzDefender AI - Einfaches Dashboard</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 40px; 
            line-height: 1.6;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
        }
        .status {
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            background: #e8f5e9;
            border-left: 5px solid #4caf50;
        }
        h1 { color: #1976d2; }
        pre { 
            background: #f5f5f5; 
            padding: 10px; 
            border-radius: 3px; 
            overflow: auto; 
        }
    </style>
</head>
<body>
    <h1>NetzDefender AI - Einfaches Dashboard</h1>
    
    <div class="status">
        <h2>Systeminformationen</h2>
        <p><strong>Betriebssystem:</strong> {{ os_name }}</p>
        <p><strong>Python-Version:</strong> {{ python_version }}</p>
        <p><strong>Hostname:</strong> {{ hostname }}</p>
        <p><strong>IP-Adresse:</strong> {{ ip }}</p>
        <p><strong>Port:</strong> {{ port }}</p>
    </div>

    <div class="status">
        <h2>Zugriffslinks</h2>
        <ul>
            <li><a href="http://127.0.0.1:{{ port }}" target="_blank">Lokaler Zugriff</a></li>
            <li><a href="http://{{ ip }}:{{ port }}" target="_blank">Netzwerkzugriff</a></li>
        </ul>
    </div>

    <div class="status">
        <h2>Systemstatus: <span style="color:green">Online</span></h2>
        <p>Das einfache Dashboard wurde erfolgreich gestartet.</p>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    # Systeminformationen sammeln
    system_info = {
        'os_name': os.name,
        'python_version': sys.version.split('\n')[0],
        'hostname': socket.gethostname(),
        'ip': socket.gethostbyname(socket.gethostname()),
        'port': 8080
    }
    return render_template_string(HTML_TEMPLATE, **system_info)

if __name__ == '__main__':
    import sys
    
    # IP und Port konfigurieren
    HOST = '0.0.0.0'  # Auf allen verfügbaren Netzwerkschnittstellen lauschen
    PORT = 8080
    
    print("\n=== NETZDEFENDER AI - EINFACHES DASHBOARD ===")
    print(f"Lokaler Zugriff:  http://127.0.0.1:{PORT}")
    print(f"Netzwerkzugriff: http://{socket.gethostbyname(socket.gethostname())}:{PORT}")
    print("\nDrücken Sie STRG+C zum Beenden\n")
    
    try:
        app.run(host=HOST, port=PORT, debug=True)
    except Exception as e:
        print(f"\nFehler beim Starten des Servers: {e}")
        print("Mögliche Ursachen:")
        print("1. Port 8080 wird bereits verwendet")
        print("2. Keine Berechtigung, den Port zu öffnen")
        print("3. Firewall blockiert den Zugriff")
        sys.exit(1)
