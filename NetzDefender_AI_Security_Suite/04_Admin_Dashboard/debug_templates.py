import os
import sys
import time
from datetime import datetime
from flask import Flask, send_from_directory, request, jsonify

# Konfiguration
PORT = 5000
HOST = '0.0.0.0'
DEBUG_MODE = True

print("\n=== TEMPLATE DEBUGGER ===")

# Pfad-Informationen
current_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(current_dir, 'templates')
template_path = os.path.join(template_dir, 'admin_dashboard.html')

# Debug-Ausgaben
print(f"Aktuelles Verzeichnis: {current_dir}")
print(f"Template-Ordner: {template_dir}")
print(f"Vollständiger Pfad: {template_path}")

# Überprüfen, ob die Datei existiert
if not os.path.exists(template_path):
    print("\n[FEHLER] Template-Datei nicht gefunden!")
    print("Bitte überprüfen Sie den Pfad und die Dateiberechtigungen.")
    sys.exit(1)

# Inhalt der Template-Datei lesen
try:
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    print("\n[ERFOLG] Template-Datei erfolgreich gelesen!")
except Exception as e:
    print(f"\n[FEHLER] Konnte Template-Datei nicht lesen: {e}")
    sys.exit(1)

# Flask-App erstellen
app = Flask(__name__)

# Globale Variable für die letzte Änderung
last_modified = time.time()

@app.route('/')
@app.route('/index.html')
def debug():
    global last_modified
    
    try:
        # Prüfe, ob die Datei existiert
        if not os.path.exists(template_path):
            return f"Template nicht gefunden: {template_path}", 404
            
        # Lade die Datei und füge Debug-Informationen hinzu
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Füge Auto-Refresh hinzu (alle 5 Sekunden)
        refresh_script = """
        <script>
            // Auto-Refresh alle 5 Sekunden
            setTimeout(function() {
                window.location.reload(1);
            }, 5000);
            
            // Debug-Informationen in der Konsole
            console.log('Seite geladen um: ' + new Date().toLocaleTimeString());
        </script>
        """
        
        # Füge den Refresh-Code vor dem schließenden </body> Tag ein
        if '</body>' in content:
            content = content.replace('</body>', f'{refresh_script}\n</body>')
        else:
            content += f'\n{refresh_script}'
            
        # Aktualisiere den letzten Änderungszeitpunkt
        last_modified = os.path.getmtime(template_path)
        
        return content, 200, {'Content-Type': 'text/html; charset=utf-8'}
        
    except Exception as e:
        # Detaillierte Fehlerinformationen
        error_msg = str(e)
        file_exists = os.path.exists(template_path)
        files = os.listdir(template_dir) if os.path.exists(template_dir) else []
        
        # Debug-Informationen
        print(f"\n[DEBUG] Fehler beim Laden der Seite:")
        print(f"- Zeit: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"- Fehler: {error_msg}")
        print(f"- Template existiert: {file_exists}")
        print(f"- Template-Pfad: {template_path}")
        print(f"- Verzeichnisinhalt: {files}")
        
        # Lese die Template-Datei erneut, falls möglich
        template_content = ''
        if file_exists:
            try:
                with open(template_path, 'r', encoding='utf-8') as f:
                    template_content = f.read(1000)  # Nur die ersten 1000 Zeichen lesen
            except Exception as read_error:
                template_content = f"Fehler beim Lesen der Datei: {read_error}"
        
        # Einfaches HTML mit Inline-Styles
        # Erstelle eine einfache Fehlerseite mit Auto-Refresh
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Fehler beim Laden des Templates</title>
            <meta charset="utf-8">
            <meta http-equiv="refresh" content="5">
            <style>
                body {{ 
                    font-family: Arial, sans-serif; 
                    margin: 20px; 
                    line-height: 1.6;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .error {{ color: #d32f2f; }}
                .success {{ color: #388e3c; }}
                pre {{
                    background: #f5f5f5;
                    padding: 15px;
                    border-radius: 4px;
                    overflow-x: auto;
                }}
                .file-list {{
                    background: #f5f5f5;
                    padding: 10px;
                    border-radius: 4px;
                    font-family: monospace;
                }}
            </style>
            <script>
                // Auto-Refresh alle 5 Sekunden
                setTimeout(function() {{
                    window.location.reload(1);
                }}, 5000);
                
                // Debug-Informationen in der Konsole
                console.log('Fehlerseite geladen um: ' + new Date().toLocaleTimeString());
            </script>
        </head>
        <body>
            <h1>Fehler beim Laden des Templates</h1>
            <p>Diese Seite aktualisiert sich automatisch alle 5 Sekunden.</p>
            
            <div class="error">
                <h2>Fehlermeldung:</h2>
                <pre>{error_msg}</pre>
            </div>
            
            <h2>Dateiinformationen:</h2>
            <ul>
                <li><strong>Zeitpunkt:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                <li><strong>Pfad:</strong> {template_path}</li>
                <li><strong>Existiert:</strong> 
                    <span class="{"success" if file_exists else "error"}">
                        {'Ja' if file_exists else 'Nein'}
                    </span>
                </li>
                <li><strong>Letzte Änderung:</strong> 
                    {datetime.fromtimestamp(os.path.getmtime(template_path)).strftime('%Y-%m-%d %H:%M:%S') if file_exists else 'N/A'}
                </li>
            </ul>
            
            <h2>Verfügbare Dateien im Template-Ordner:</h2>
            <div class="file-list">
                {''.join(f'• {f}<br>' for f in files) if files else 'Keine Dateien gefunden'}
            </div>
            
            <h2>Erste 1000 Zeichen der Template-Datei:</h2>
            <pre>{template_content if 'template_content' in locals() else 'Konnte Inhalt nicht lesen'}</pre>
            
            <h2>Systeminformationen:</h2>
            <ul>
                <li><strong>Python-Version:</strong> {sys.version.split()[0]}</li>
                <li><strong>Betriebssystem:</strong> {sys.platform}</li>
                <li><strong>Aktuelles Verzeichnis:</strong> {os.getcwd()}</li>
            </ul>
        </body>
        </html>
        """, 500

def get_local_ip():
    """Ermittelt die lokale IP-Adresse für den Netzwerkzugriff"""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Verbindung zu einem öffentlichen DNS-Server
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

if __name__ == '__main__':
    # Konfiguration
    PORT = 5000
    HOST = '0.0.0.0'  # Hört auf alle verfügbaren Schnittstellen
    
    # Lokale IP für den Netzwerkzugriff
    local_ip = get_local_ip()
    
    print("\n=== SERVER KONFIGURATION ===")
    print(f"Server wird gestartet auf: {HOST}:{PORT}")
    print(f"\nZugriffsmöglichkeiten:")
    print(f"- Lokal:      http://localhost:{PORT}")
    print(f"- Netzwerk:   http://{local_ip}:{PORT}")
    print("\nDrücken Sie STRG+C zum Beenden")
    
    # Server starten
    try:
        app.run(
            host=HOST,
            port=PORT,
            debug=True,
            use_reloader=False,
            threaded=True
        )
    except Exception as e:
        print(f"\n[FEHLER] Server konnte nicht gestartet werden: {e}")
        if "Address already in use" in str(e):
            print("Möglicherweise läuft bereits ein Server auf diesem Port.")
        sys.exit(1)
