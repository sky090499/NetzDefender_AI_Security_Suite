# 🛡️ NetzDefender AI - Companion App API
# 🔒 Entwickelt von Cedric Lauterbach - 2025

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import threading
from datetime import datetime
from app_interface.ai_assistant import ai_assistant
from core.database import db
from core.network_monitor import network_monitor
from core.alert_system import alert_system
from config.settings import CONFIG

# Separate Flask App für die Companion App
companion_app = Flask(__name__, 
                     template_folder='../app_interface/templates',
                     static_folder='../app_interface/static')
CORS(companion_app)

@companion_app.route('/')
def dashboard():
    """Haupt-Dashboard der Companion App."""
    return render_template('dashboard.html')

@companion_app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """Chat-Endpoint für KI-Assistent."""
    try:
        data = request.get_json()
        user_query = data.get('message', '')
        user_id = data.get('user_id', 'anonymous')
        
        if not user_query:
            return jsonify({"error": "Keine Nachricht erhalten"}), 400
        
        # Verarbeite Anfrage mit KI-Assistent
        response = ai_assistant.process_query(user_query, user_id)
        
        return jsonify({
            "success": True,
            "response": response['response'],
            "intent": response['intent'],
            "suggestions": response.get('suggestions', []),
            "data": response.get('data'),
            "timestamp": response['timestamp']
        })
        
    except Exception as e:
        return jsonify({"error": f"Chat-Fehler: {str(e)}"}), 500

@companion_app.route('/api/attacks/summary')
def get_attack_summary():
    """Holt Angriffs-Zusammenfassung für Dashboard."""
    try:
        hours = request.args.get('hours', 24, type=int)
        summary = ai_assistant.get_attack_summary(hours)
        
        return jsonify({
            "success": True,
            "summary": summary
        })
        
    except Exception as e:
        return jsonify({"error": f"Fehler beim Laden der Zusammenfassung: {str(e)}"}), 500

@companion_app.route('/api/attacks/recent')
def get_recent_attacks():
    """Holt die neuesten Angriffe."""
    try:
        limit = request.args.get('limit', 20, type=int)
        events = db.get_recent_events(limit)
        
        return jsonify({
            "success": True,
            "attacks": events,
            "count": len(events)
        })
        
    except Exception as e:
        return jsonify({"error": f"Fehler beim Laden der Angriffe: {str(e)}"}), 500

@companion_app.route('/api/system/status')
def get_system_status():
    """Holt aktuellen Systemstatus."""
    try:
        network_stats = network_monitor.get_network_statistics()
        alert_stats = alert_system.get_alert_statistics()
        
        status = {
            "system_running": True,
            "monitoring_active": network_stats.get('monitoring_active', False),
            "total_connections": network_stats.get('total_connections', 0),
            "suspicious_ips": network_stats.get('suspicious_ips_count', 0),
            "total_alerts": alert_stats.get('total_alerts', 0),
            "last_update": datetime.now().isoformat(),
            "mode": CONFIG.get('run_mode', 'unknown')
        }
        
        return jsonify({
            "success": True,
            "status": status
        })
        
    except Exception as e:
        return jsonify({"error": f"Fehler beim Systemstatus: {str(e)}"}), 500

@companion_app.route('/api/notifications/register', methods=['POST'])
def register_for_notifications():
    """Registriert Gerät für Push-Benachrichtigungen."""
    try:
        data = request.get_json()
        device_token = data.get('device_token')
        user_id = data.get('user_id', 'anonymous')
        
        # Hier würde normalerweise die Registrierung in der DB gespeichert
        # Für Demo-Zwecke einfach bestätigen
        
        return jsonify({
            "success": True,
            "message": "Erfolgreich für Benachrichtigungen registriert",
            "device_token": device_token
        })
        
    except Exception as e:
        return jsonify({"error": f"Registrierungsfehler: {str(e)}"}), 500

@companion_app.route('/api/statistics/dashboard')
def get_dashboard_statistics():
    """Holt Statistiken für das Dashboard."""
    try:
        # Verschiedene Zeiträume
        stats_1h = db.get_attack_statistics(1)
        stats_24h = db.get_attack_statistics(24)
        stats_7d = db.get_attack_statistics(168)
        
        dashboard_data = {
            "current_hour": {
                "attacks": stats_1h['total_attacks'],
                "top_attacker": stats_1h['top_attackers'][0] if stats_1h['top_attackers'] else None
            },
            "today": {
                "attacks": stats_24h['total_attacks'],
                "attack_types": stats_24h['attack_types'][:5],
                "top_attackers": stats_24h['top_attackers'][:5]
            },
            "week": {
                "attacks": stats_7d['total_attacks'],
                "daily_average": round(stats_7d['total_attacks'] / 7, 1)
            },
            "trends": {
                "hourly_change": stats_1h['total_attacks'],
                "daily_change": stats_24h['total_attacks'] - (stats_7d['total_attacks'] / 7)
            }
        }
        
        return jsonify({
            "success": True,
            "statistics": dashboard_data
        })
        
    except Exception as e:
        return jsonify({"error": f"Statistik-Fehler: {str(e)}"}), 500

@companion_app.route('/api/ip/analyze', methods=['POST'])
def analyze_ip():
    """Analysiert eine spezifische IP-Adresse."""
    try:
        data = request.get_json()
        ip_address = data.get('ip')
        
        if not ip_address:
            return jsonify({"error": "IP-Adresse erforderlich"}), 400
        
        # IP-Analyse
        is_blacklisted = db.is_blacklisted(ip_address)
        is_whitelisted = db.is_whitelisted(ip_address)
        
        # Vereinfachte Analyse - in echter App würde man mehr Details aus DB holen
        analysis = {
            "ip": ip_address,
            "status": "blacklisted" if is_blacklisted else "whitelisted" if is_whitelisted else "unknown",
            "blacklisted": is_blacklisted,
            "whitelisted": is_whitelisted,
            "risk_level": "high" if is_blacklisted else "low" if is_whitelisted else "medium",
            "analysis_time": datetime.now().isoformat()
        }
        
        return jsonify({
            "success": True,
            "analysis": analysis
        })
        
    except Exception as e:
        return jsonify({"error": f"IP-Analyse-Fehler: {str(e)}"}), 500

@companion_app.route('/api/health')
def app_health():
    """Health Check für die Companion App."""
    return jsonify({
        "status": "healthy",
        "app": "NetzDefender AI Companion",
        "version": "2025.1.0",
        "timestamp": datetime.now().isoformat()
    })

class CompanionAppServer:
    """Server Manager für die Companion App."""
    
    def __init__(self):
        self.server_thread = None
        self.running = False
        self.port = CONFIG.get('api_port', 5000) + 1  # Companion App auf Port 5001
    
    def start(self):
        """Startet den Companion App Server."""
        if self.running:
            return
        
        self.running = True
        self.server_thread = threading.Thread(
            target=self._run_server,
            daemon=True
        )
        self.server_thread.start()
        
        print(f"[COMPANION] App gestartet auf Port {self.port}")
    
    def _run_server(self):
        """Läuft den Flask-Server für die Companion App."""
        try:
            companion_app.run(
                host='0.0.0.0',
                port=self.port,
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            print(f"[ERROR] Companion App Server Fehler: {e}")
    
    def stop(self):
        """Stoppt den Companion App Server."""
        self.running = False
        print("[COMPANION] App gestoppt")

# Globale Companion App Server Instanz
companion_server = CompanionAppServer()
