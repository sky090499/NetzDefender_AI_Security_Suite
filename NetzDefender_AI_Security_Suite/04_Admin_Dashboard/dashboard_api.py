import os
import json
import random
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)

# Testdaten generieren
def generate_test_data():
    """Generiert Testdaten für das Dashboard."""
    now = datetime.now()
    
    # Letzte 24 Stunden für das Liniendiagramm
    hours = 24
    time_points = [(now - timedelta(hours=i)).strftime('%H:%M') for i in range(hours-1, -1, -1)]
    
    # Generiere separate Daten für blockierte und erfolgreiche Angriffe
    blocked_attacks = [random.randint(0, 15) for _ in range(hours)]
    successful_attacks = [random.randint(0, 5) for _ in range(hours)]
    
    # Gesamtstatistiken
    total_attacks = sum(blocked_attacks) + sum(successful_attacks)
    blocked_count = sum(blocked_attacks)
    success_count = sum(successful_attacks)
    blocked_rate = round((blocked_count / total_attacks) * 100, 1) if total_attacks > 0 else 0
    
    # Angriffsdaten für die letzten 7 Tage
    days_7 = [(now - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
    weekly_attacks = [random.randint(50, 200) for _ in range(7)]
    weekly_blocked = [random.randint(int(a * 0.9), a) for a in weekly_attacks]  # 90-100% block rate
    
    return {
        'status': 'online',
        'version': '1.0.0',
        'last_updated': now.isoformat(),
        'stats': {
            'total_attacks': total_attacks,
            'blocked_attacks': blocked_count,
            'successful_attacks': success_count,
            'blocked_rate': blocked_rate,
            'active_threats': random.randint(0, 10),
            'protected_devices': random.randint(1, 50),
            'threats_24h': random.randint(5, 50),
            'threats_trend': random.uniform(-15, 15)
        },
        'attack_types': {
            'Brute Force': random.randint(10, 50),
            'DDoS': random.randint(5, 30),
            'Malware': random.randint(15, 40),
            'Phishing': random.randint(8, 35),
            'SQL Injection': random.randint(3, 20),
            'XSS': random.randint(5, 25),
            'Zero-Day': random.randint(1, 10),
            'Andere': random.randint(5, 25)
        },
        'timeline': {
            'labels': time_points,
            'blocked_attacks': blocked_attacks,
            'successful_attacks': successful_attacks
        },
        'weekly_stats': {
            'labels': days_7,
            'total_attacks': weekly_attacks,
            'blocked_attacks': weekly_blocked
        },
        'server_status': {
            'cpu_usage': random.randint(10, 90),
            'memory_usage': random.randint(20, 80),
            'disk_usage': random.randint(30, 70),
            'network_in': random.randint(100, 1000),
            'network_out': random.randint(50, 800),
            'last_updated': now.isoformat()
        },
        'recent_attacks': [
            {
                'id': i,
                'time': (now - timedelta(minutes=random.randint(1, 1440))).strftime('%Y-%m-%d %H:%M'),
                'type': random.choice(['Brute Force', 'DDoS', 'Malware', 'Phishing', 'SQL Injection', 'XSS']),
                'source_ip': f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
                'target': f"Server {random.choice(['A', 'B', 'C', 'D'])}",
                'severity': random.choice(['low', 'medium', 'high', 'critical']),
                'blocked': random.choice([True, True, True, False]),  # 75% block rate
                'details': {
                    'method': random.choice(['GET', 'POST', 'PUT', 'DELETE']),
                    'endpoint': f"/api/{random.choice(['login', 'users', 'data', 'admin'])}",
                    'user_agent': random.choice([
                        'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                        'Mozilla/5.0 (Linux; Android 10; SM-G981B)',
                        'Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X)',
                        'python-requests/2.25.1',
                        'curl/7.68.0'
                    ])
                }
            } for i in range(1, 11)
        ]
    }

# API-Endpunkte
@app.route('/api/status')
def api_status():
    """Grundlegende Statusinformationen zurückgeben."""
    return jsonify({
        'status': 'online',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/dashboard')
def dashboard_data():
    """Haupt-Dashboard-Daten."""
    return jsonify(generate_test_data())

@app.route('/api/attack-stats')
def attack_stats():
    """Statistiken zu Angriffen."""
    data = generate_test_data()
    return jsonify({
        'total': data['stats']['total_attacks'],
        'blocked': data['stats']['blocked_attacks'],
        'active': data['stats']['active_threats'],
        'devices': data['stats']['protected_devices']
    })

@app.route('/api/attack-types')
def attack_types():
    """Verteilung der Angriffstypen."""
    data = generate_test_data()
    return jsonify(data['attack_types'])

@app.route('/api/timeline')
def timeline():
    """Zeitlicher Verlauf der Angriffe."""
    data = generate_test_data()
    return jsonify({
        'labels': data['timeline']['labels'],
        'data': data['timeline']['data']
    })

@app.route('/api/recent-attacks')
def recent_attacks():
    """Letzte Angriffe."""
    data = generate_test_data()
    return jsonify(data['recent_attacks'])

# Statische Dateien für das Dashboard
@app.route('/')
def serve_dashboard():
    """Dashboard-HTML ausliefern."""
    return send_from_directory('templates', 'admin_dashboard.html')

@app.route('/<path:path>')
def serve_static(path):
    """Statische Dateien ausliefern."""
    return send_from_directory('templates', path)

if __name__ == '__main__':
    # Server starten
    print("\n=== NETZDEFENDER DASHBOARD API ===")
    print("Starte Server auf Port 5001...")
    print("Zugriff auf das Dashboard: http://localhost:5001")
    print("API-Endpunkte:")
    print("- /api/status - Serverstatus")
    print("- /api/dashboard - Komplette Dashboard-Daten")
    print("- /api/attack-stats - Angriffsstatistiken")
    print("- /api/attack-types - Verteilung der Angriffstypen")
    print("- /api/timeline - Zeitlicher Verlauf")
    print("- /api/recent-attacks - Letzte Angriffe")
    print("\nDrücken Sie STRG+C zum Beenden")
    
    app.run(host='0.0.0.0', port=5001, debug=True)
