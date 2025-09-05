import os
import sys
import socket
from flask import Flask, render_template, jsonify

# Pfad zum Template-Ordner
TEMPLATE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))

app = Flask(__name__, template_folder=TEMPLATE_DIR)

@app.route('/')
def dashboard():
    """Hauptdashboard-Route."""
    try:
        return render_template('admin_dashboard.html')
    except Exception as e:
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>NetzDefender AI - Dashboard Fehler</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                .error {{ color: #d32f2f; background: #ffebee; padding: 20px; border-radius: 5px; }}
                .info {{ margin-top: 20px; padding: 15px; background: #e3f2fd; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <h1>⚠️ Dashboard Fehler</h1>
            <div class="error">
                <h3>Fehler beim Laden des Dashboards:</h3>
                <pre>{str(e)}</pre>
            </div>
            <div class="info">
                <h3>Nächste Schritte:</h3>
                <ol>
                    <li>Stellen Sie sicher, dass die Template-Datei existiert: <code>{os.path.join(TEMPLATE_DIR, 'admin_dashboard.html')}</code></li>
                    <li>Überprüfen Sie die Dateiberechtigungen</li>
                    <li>Starten Sie den Server neu</li>
                </ol>
            </div>
        </body>
        </html>
        """, 500

@app.route('/api/status')
def api_status():
    """API-Endpunkt für Systemstatus."""
    return jsonify({
        'status': 'online',
        'version': '1.0.0',
        'hostname': socket.gethostname(),
        'ip': socket.gethostbyname(socket.gethostname())
    })

def get_local_ip():
    """Ermittelt die lokale IP-Adresse."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return socket.gethostbyname(socket.gethostname())

if __name__ == "__main__":
    # Lokale IP ermitteln
    local_ip = get_local_ip()
    port = 8080
    
    print("\n" + "="*60)
    print("NETZDEFENDER AI - ADMIN DASHBOARD")
    print("="*60)
    print(f"Lokale URL:    http://127.0.0.1:{port}")
    print(f"Netzwerk-URL: http://{local_ip}:{port}")
    print("="*60)
    print("Drücken Sie STRG+C zum Beenden")
    print("="*60 + "\n")
    
    # Server starten
    try:
        app.run(host='0.0.0.0', port=port, debug=True)
    except Exception as e:
        print(f"\n[FEHLER] Server konnte nicht gestartet werden: {e}")
        print("Mögliche Ursachen:")
        print("1. Ein anderer Dienst verwendet bereits Port 8080")
        print("2. Keine Berechtigung, den Port zu öffnen")
        print("3. Firewall blockiert den Zugriff")
        sys.exit(1)
