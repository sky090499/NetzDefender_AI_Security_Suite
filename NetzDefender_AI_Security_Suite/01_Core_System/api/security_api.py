# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps
import threading
from datetime import datetime
from config.settings import CONFIG
from core.database import db
from core.network_monitor import network_monitor
from core.alert_system import alert_system
from utils.logger import log_event

app = Flask(__name__)
CORS(app)

def require_auth(f):
    """Decorator für API-Authentifizierung."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not CONFIG["api_auth_required"]:
            return f(*args, **kwargs)
        
        token = request.headers.get('Authorization')
        if not token or token != f"Bearer {CONFIG['api_token']}":
            return jsonify({"error": "Unauthorized"}), 401
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/status', methods=['GET'])
@require_auth
def get_system_status():
    """Holt den aktuellen Systemstatus."""
    try:
        stats = network_monitor.get_network_statistics()
        alert_stats = alert_system.get_alert_statistics()
        
        status = {
            "system": {
                "status": "running",
                "mode": CONFIG["run_mode"],
                "simulation_mode": CONFIG["simulation_mode"],
                "timestamp": datetime.now().isoformat()
            },
            "monitoring": {
                "active": network_monitor.monitoring,
                "scan_interval": CONFIG["scan_interval_seconds"]
            },
            "network": stats,
            "alerts": alert_stats,
            "configuration": {
                "blacklist_enabled": CONFIG["blacklist_enabled"],
                "ml_enabled": CONFIG["ml_enabled"],
                "api_enabled": CONFIG["api_enabled"]
            }
        }
        
        return jsonify(status)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/events', methods=['GET'])
@require_auth
def get_security_events():
    """Holt Sicherheitsereignisse."""
    try:
        limit = request.args.get('limit', 100, type=int)
        events = db.get_recent_events(limit)
        
        return jsonify({
            "events": events,
            "count": len(events),
            "limit": limit
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/statistics', methods=['GET'])
@require_auth
def get_attack_statistics():
    """Holt Angriffs-Statistiken."""
    try:
        hours = request.args.get('hours', 24, type=int)
        stats = db.get_attack_statistics(hours)
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/blacklist', methods=['GET'])
@require_auth
def get_blacklist():
    """Holt die aktuelle Blacklist."""
    try:
        # Diese Implementierung würde die Blacklist aus der DB holen
        # Vereinfacht für Demo
        return jsonify({
            "blacklisted_ips": list(network_monitor.suspicious_ips),
            "count": len(network_monitor.suspicious_ips)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/blacklist', methods=['POST'])
@require_auth
def add_to_blacklist():
    """Fügt eine IP zur Blacklist hinzu."""
    try:
        data = request.get_json()
        ip = data.get('ip')
        reason = data.get('reason', 'Manual addition via API')
        
        if not ip:
            return jsonify({"error": "IP address required"}), 400
        
        success = db.add_to_blacklist(ip, reason)
        
        if success:
            log_event(f"🚫 IP {ip} via API zur Blacklist hinzugefügt")
            return jsonify({"message": f"IP {ip} successfully blacklisted"})
        else:
            return jsonify({"error": "Failed to blacklist IP"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/whitelist', methods=['POST'])
@require_auth
def add_to_whitelist():
    """Fügt eine IP zur Whitelist hinzu."""
    try:
        data = request.get_json()
        ip = data.get('ip')
        description = data.get('description', 'Added via API')
        
        if not ip:
            return jsonify({"error": "IP address required"}), 400
        
        # Whitelist-Implementierung (vereinfacht)
        log_event(f"✅ IP {ip} via API zur Whitelist hinzugefügt")
        return jsonify({"message": f"IP {ip} successfully whitelisted"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/alerts/recent', methods=['GET'])
@require_auth
def get_recent_alerts():
    """Holt die neuesten Alerts."""
    try:
        limit = request.args.get('limit', 50, type=int)
        alerts = alert_system.get_recent_alerts(limit)
        
        return jsonify({
            "alerts": alerts,
            "count": len(alerts)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/alerts/test', methods=['POST'])
@require_auth
def test_alerts():
    """Testet das Alert-System."""
    try:
        alert_system.test_alert_system()
        return jsonify({"message": "Alert system test initiated"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/config', methods=['GET'])
@require_auth
def get_configuration():
    """Holt die aktuelle Konfiguration."""
    try:
        # Sichere Konfiguration (ohne sensible Daten)
        safe_config = {
            "run_mode": CONFIG["run_mode"],
            "simulation_mode": CONFIG["simulation_mode"],
            "scan_interval_seconds": CONFIG["scan_interval_seconds"],
            "blacklist_enabled": CONFIG["blacklist_enabled"],
            "ml_enabled": CONFIG["ml_enabled"],
            "alert_on_attack": CONFIG["alert_on_attack"],
            "email_alerts_enabled": CONFIG["email_alerts_enabled"],
            "webhook_alerts_enabled": CONFIG["webhook_alerts_enabled"],
            "max_connections_per_ip": CONFIG["max_connections_per_ip"],
            "suspicious_request_threshold": CONFIG["suspicious_request_threshold"]
        }
        
        return jsonify(safe_config)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/config', methods=['PUT'])
@require_auth
def update_configuration():
    """Aktualisiert die Konfiguration."""
    try:
        data = request.get_json()
        
        # Nur bestimmte Konfigurationswerte erlauben
        allowed_updates = [
            "scan_interval_seconds", "max_connections_per_ip", 
            "suspicious_request_threshold", "blacklist_enabled",
            "alert_on_attack", "email_alerts_enabled"
        ]
        
        updated = []
        for key, value in data.items():
            if key in allowed_updates:
                CONFIG[key] = value
                updated.append(key)
        
        if updated:
            log_event(f"⚙️ Konfiguration via API aktualisiert: {', '.join(updated)}")
            return jsonify({
                "message": "Configuration updated successfully",
                "updated_fields": updated
            })
        else:
            return jsonify({"error": "No valid fields to update"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/monitoring/start', methods=['POST'])
@require_auth
def start_monitoring():
    """Startet das Netzwerk-Monitoring."""
    try:
        network_monitor.start_monitoring()
        return jsonify({"message": "Network monitoring started"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/monitoring/stop', methods=['POST'])
@require_auth
def stop_monitoring():
    """Stoppt das Netzwerk-Monitoring."""
    try:
        network_monitor.stop_monitoring()
        return jsonify({"message": "Network monitoring stopped"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/simulate/attack', methods=['POST'])
@require_auth
def simulate_attack():
    """Simuliert einen Angriff für Testzwecke."""
    try:
        if not CONFIG["simulation_mode"]:
            return jsonify({"error": "Simulation mode not enabled"}), 400
        
        event_id = network_monitor.simulate_attack_detection()
        return jsonify({
            "message": "Attack simulation completed",
            "event_id": event_id
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Einfacher Health Check (ohne Auth)."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "NetzDefender AI 2025.1"
    })

class APIServer:
    """API-Server Manager."""
    
    def __init__(self):
        self.server_thread = None
        self.running = False
    
    def start(self):
        """Startet den API-Server."""
        if self.running:
            return
        
        self.running = True
        self.server_thread = threading.Thread(
            target=self._run_server, 
            daemon=True
        )
        self.server_thread.start()
        
        log_event(f"🌐 API-Server gestartet auf {CONFIG['api_host']}:{CONFIG['api_port']}")
    
    def _run_server(self):
        """Läuft den Flask-Server."""
        try:
            app.run(
                host=CONFIG["api_host"],
                port=CONFIG["api_port"],
                debug=CONFIG["debug_mode"],
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            log_event(f"❌ API-Server Fehler: {e}")
    
    def stop(self):
        """Stoppt den API-Server."""
        self.running = False
        log_event("🌐 API-Server gestoppt")

# Globale API-Server-Instanz
api_server = APIServer()
