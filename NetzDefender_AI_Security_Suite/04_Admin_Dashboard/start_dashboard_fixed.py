import os
import sys
import socket
from admin_dashboard_api import AdminDashboardAPI

def check_port_in_use(port, host='0.0.0.0'):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) == 0

def start_dashboard():
    print("\n=== NETZDEFENDER AI - DASHBOARD STARTEN ===")
    
    # Konfiguration
    config = {
        "live_server_host": "localhost",
        "live_server_port": 5001,
        "training_server_host": "localhost",
        "training_server_port": 5002,
        "test_server_host": "localhost",
        "test_server_port": 5003,
        "dashboard_host": "0.0.0.0",
        "dashboard_port": 8080
    }
    
    # Port-Überprüfung
    if check_port_in_use(config["dashboard_port"]):
        print(f"\nFEHLER: Port {config['dashboard_port']} wird bereits verwendet.")
        print("Bitte beenden Sie andere Anwendungen, die diesen Port verwenden könnten.")
        sys.exit(1)
    
    # Template-Ordner überprüfen
    template_path = os.path.join(os.path.dirname(__file__), 'templates')
    if not os.path.exists(template_path):
        print("\nWARNUNG: Template-Ordner nicht gefunden!")
        print(f"Erwarteter Pfad: {template_path}")
        print("Stelle sicher, dass die Templates vorhanden sind.")
    
    # Admin Dashboard initialisieren
    try:
        dashboard = AdminDashboardAPI(config)
        app = dashboard.app  # Zugriff auf die Flask-App
        
        # Startmeldung
        host = config["dashboard_host"]
        port = config["dashboard_port"]
        
        print(f"\nStarte Dashboard auf: http://{host}:{port}")
        print(f"Netzwerkzugriff: http://{socket.gethostbyname(socket.gethostname())}:{port}")
        print("\nDrücken Sie STRG+C zum Beenden\n")
        
        # Server starten
        app.run(host=host, port=port, debug=True, use_reloader=False)
        
    except Exception as e:
        print(f"\nFEHLER beim Starten des Dashboards: {e}")
        print("\nMögliche Ursachen:")
        print("1. Fehler in der Dashboard-Konfiguration")
        print("2. Fehlende Abhängigkeiten")
        print("3. Port bereits in Verwendung")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    start_dashboard()
