from flask import Flask, render_template, jsonify, send_from_directory, request
from demo_detector import DemoDetector
import threading
import time
from datetime import datetime, timedelta
import json
import os
import random
from pathlib import Path
from typing import Dict, List, Any, Optional

# Pfade für Templates und Static Dateien
BASE_DIR = Path(__file__).parent
TEMPLATE_DIR = os.path.join(BASE_DIR, 'demo_dashboard', 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'demo_dashboard', 'static')

app = Flask(__name__, 
            template_folder=TEMPLATE_DIR,
            static_folder=STATIC_DIR,
            static_url_path='/static')

# Initialisiere den Detektor
app.detector = DemoDetector()

# Globale Variablen für die Demo
attack_log: List[Dict[str, Any]] = []
stats = {
    'total_requests': 0,
    'attack_attempts': 0,
    'attack_types': {},
    'last_updated': datetime.now().isoformat(),
    'top_attackers': {},
    'requests_per_minute': 0,
    'detection_accuracy': 0.0
}

# Sperre für Thread-Sicherheit
import threading
log_lock = threading.Lock()

def generate_demo_traffic():
    """
    Generiert kontinuierlich simulierten Netzwerkverkehr für die Demo.
    """
    global attack_log, stats
    
    # Generiere initiale Demo-Daten
    initial_attacks = app.detector.generate_simulation_data(count=20)
    
    with log_lock:
        attack_log.extend(initial_attacks)
        # Aktualisiere Statistiken basierend auf den initialen Angriffen
        for attack in initial_attacks:
            if attack['is_attack']:
                stats['attack_attempts'] += 1
                stats['attack_types'][attack['type']] = stats['attack_types'].get(attack['type'], 0) + 1
                
                # Tracke Top-Angreifer
                ip = attack['ip']
                if ip in stats['top_attackers']:
                    stats['top_attackers'][ip] += 1
                else:
                    stats['top_attackers'][ip] = 1
        
        stats['total_requests'] += len(initial_attacks)
        stats['last_updated'] = datetime.now().isoformat()
    
    # Starte kontinuierliche Generierung von Demo-Daten
    while True:
        try:
            # Generiere zufällig zwischen 1-3 neue Angriffe
            new_attacks = app.detector.generate_simulation_data(
                count=random.randint(1, 3)
            )
            
            with log_lock:
                # Füge neue Angriffe zum Log hinzu
                attack_log.extend(new_attacks)
                
                # Aktualisiere Statistiken
                for attack in new_attacks:
                    if attack['is_attack']:
                        stats['attack_attempts'] += 1
                        stats['attack_types'][attack['type']] = stats['attack_types'].get(attack['type'], 0) + 1
                        
                        # Tracke Top-Angreifer
                        ip = attack['ip']
                        if ip in stats['top_attackers']:
                            stats['top_attackers'][ip] += 1
                        else:
                            stats['top_attackers'][ip] = 1
                
                stats['total_requests'] += len(new_attacks)
                stats['last_updated'] = datetime.now().isoformat()
                
                # Berechne Requests pro Minute (einfache Schätzung)
                if len(attack_log) > 1:
                    time_span = (datetime.fromisoformat(attack_log[-1]['timestamp']) - 
                                datetime.fromisoformat(attack_log[0]['timestamp'])).total_seconds()
                    if time_span > 0:
                        stats['requests_per_minute'] = int((len(attack_log) / time_span) * 60)
                
                # Begrenze die Größe des Logs auf 1000 Einträge
                if len(attack_log) > 1000:
                    attack_log = attack_log[-1000:]
                
                # Aktualisiere die Erkennungsgenauigkeit (zufällig zwischen 95-99% für die Demo)
                stats['detection_accuracy'] = round(95.0 + (random.random() * 4.0), 1)
            
            # Warte eine zufällige Zeit bis zum nächsten Batch (1-5 Sekunden)
            time.sleep(random.uniform(1.0, 5.0))
            
        except Exception as e:
            print(f"Fehler in generate_demo_traffic: {str(e)}")
            time.sleep(5)  # Bei Fehlern kurz warten

@app.route('/')
def dashboard():
    """Hauptroute für das Dashboard."""
    return render_template('index.html')

@app.route('/api/attack-log')
def get_attack_log():
    """API-Endpunkt zum Abrufen der Angriffsprotokolle."""
    with log_lock:
        # Sortiere nach Zeitstempel (neueste zuerst)
        sorted_log = sorted(attack_log, 
                          key=lambda x: x.get('timestamp', ''), 
                          reverse=True)
        return jsonify(sorted_log[:100])  # Sende nur die 100 neuesten Einträge

@app.route('/api/stats')
def get_stats():
    """API-Endpunkt für aktuelle Statistiken."""
    with log_lock:
        # Berechne zusätzliche Statistiken
        stats['attack_types_distribution'] = {
            k: v for k, v in sorted(
                stats['attack_types'].items(), 
                key=lambda item: item[1], 
                reverse=True
            )
        }
        
        # Top 5 Angreifer
        stats['top_attackers_list'] = [
            {'ip': ip, 'count': count} 
            for ip, count in sorted(
                stats['top_attackers'].items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        ]
        
        # Angriffe der letzten 24 Stunden
        stats['recent_attacks'] = sum(
            1 for entry in attack_log 
            if datetime.now() - datetime.fromisoformat(entry.get('timestamp', '2000-01-01')) < timedelta(hours=24)
        )
        
        return jsonify(stats)

@app.route('/api/attack-types')
def get_attack_types():
    """Gibt eine Liste aller bekannten Angriffstypen zurück."""
    attack_types = [
        'SQL Injection', 'XSS', 'Path Traversal', 'Command Injection',
        'File Inclusion', 'SSRF', 'LFI', 'RFI', 'XXE', 'CSRF',
        'Server-Side Template Injection', 'Deserialization',
        'Server-Side Request Forgery', 'XML External Entity',
        'Remote Code Execution', 'Local File Inclusion',
        'Remote File Inclusion', 'Cross-Site Request Forgery'
    ]
    return jsonify(sorted(attack_types))

@app.route('/api/simulate-attack', methods=['POST'])
def simulate_attack():
    """Simuliert einen Angriff basierend auf den übergebenen Parametern."""
    try:
        data = request.get_json() or {}
        
        # Standardwerte
        attack_type = data.get('type', 'random')
        custom_payload = data.get('payload')
        custom_path = data.get('path', '/')
        
        # Definiere verschiedene Angriffsmuster
        attack_patterns = {
            'sql': {
                'path': "/login.php", 
                'payload': "' OR '1'='1", 
                'type': "SQL Injection",
                'description': 'Versuchte SQL-Injection zur Umgehung der Authentifizierung',
                'severity': 0.9
            },
            'xss': {
                'path': "/search", 
                'payload': "<script>alert('XSS')</script>", 
                'type': "XSS",
                'description': 'Cross-Site Scripting Angriff erkannt',
                'severity': 0.7
            },
            'path': {
                'path': "/admin", 
                'payload': "../../../etc/passwd", 
                'type': "Path Traversal",
                'description': 'Versuchter Zugriff auf sensible Systemdateien',
                'severity': 0.8
            },
            'command': {
                'path': "/api/exec", 
                'payload': "|cat /etc/passwd", 
                'type': "Command Injection",
                'description': 'Versuchte Kommandoinjektion erkannt',
                'severity': 0.95
            },
            'lfi': {
                'path': "/include.php", 
                'payload': "file=../../../../etc/passwd", 
                'type': "Local File Inclusion",
                'description': 'Versuchter LFI-Angriff erkannt',
                'severity': 0.85
            },
            'ssrf': {
                'path': "/api/fetch", 
                'payload': "url=http://internal-server:8080/admin", 
                'type': "SSRF",
                'description': 'Versuchter Server-Side Request Forgery Angriff',
                'severity': 0.75
            }
        }
        
        # Wähle den Angriffstyp aus
        if attack_type == 'random':
            attack = random.choice(list(attack_patterns.values()))
        else:
            attack = attack_patterns.get(attack_type)
            if not attack:
                return jsonify({
                    'success': False,
                    'message': f'Unbekannter Angriffstyp: {attack_type}'
                }), 400
        
        # Überschreibe mit benutzerdefinierten Werten, falls vorhanden
        if custom_payload:
            attack['payload'] = custom_payload
        if custom_path:
            attack['path'] = custom_path
        
        # Führe die Angriffserkennung durch
        result = app.detector.detect_attack(
            path=attack['path'],
            payload=attack['payload'],
            method='POST' if attack_type == 'post' else 'GET'
        )
        
        # Erstelle einen Log-Eintrag
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': attack['type'],
            'path': attack['path'],
            'payload': attack['payload'][:500],  # Begrenze die Länge des Payloads
            'severity': result.get('severity', attack.get('severity', 0.7)),
            'ip': result.get('ip', '192.168.1.' + str(random.randint(1, 254))),
            'user_agent': result.get('user_agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'),
            'method': 'POST' if attack_type == 'post' else 'GET',
            'confidence': result.get('confidence', 0.9),
            'details': attack.get('description', attack['type'] + ' Angriff erkannt')
        }
        
        # Füge den Eintrag zum Log hinzu
        with log_lock:
            attack_log.append(log_entry)
            
            # Aktualisiere Statistiken
            if result.get('is_attack', True):
                stats['attack_attempts'] += 1
                stats['attack_types'][attack['type']] = stats['attack_types'].get(attack['type'], 0) + 1
                
                # Tracke Top-Angreifer
                ip = log_entry['ip']
                if ip in stats['top_attackers']:
                    stats['top_attackers'][ip] += 1
                else:
                    stats['top_attackers'][ip] = 1
            
            stats['total_requests'] += 1
            stats['last_updated'] = datetime.now().isoformat()
        
        return jsonify({
            'success': True,
            'message': f"{attack['type']} Angriff erfolgreich simuliert!",
            'detected': result.get('is_attack', False),
            'log_entry': log_entry,
            'analysis': {
                'confidence': result.get('confidence', 0.0),
                'severity': result.get('severity', 0.0),
                'findings': result.get('details', {}).get('findings', [])
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Fehler bei der Simulation: {str(e)}'
        }), 500

@app.route('/api/clear-logs', methods=['POST'])
def clear_logs():
    """Löscht alle Angriffsprotokolle."""
    global attack_log
    with log_lock:
        attack_log = []
        return jsonify({'success': True, 'message': 'Protokolle wurden gelöscht'})

if __name__ == '__main__':
    # Starte den Demo-Traffic in einem separaten Thread
    traffic_thread = threading.Thread(target=generate_demo_traffic)
    traffic_thread.daemon = True
    traffic_thread.start()
    
    # Starte den Flask-Server mit automatischer Neuladung im Debug-Modus
    app.run(
        host='0.0.0.0', 
        port=5001, 
        debug=True, 
        use_reloader=True,
        threaded=True
    )
    print("\n=== WICHTIGE HINWEISE FÜR DEN ZUGRIFF VON EXTERN ===")
    print("1. Der Server ist jetzt von anderen Geräten im Netzwerk erreichbar")
    print("2. Zugriff über die IP-Adresse dieses PCs und Port 5001 (z.B. http://Ihre-IP:5001)")
    print("3. Stellen Sie sicher, dass Port 5001 in Ihrer Firewall freigegeben ist")
    print("4. FÜR PRODUKTION: Bitte fügen Sie eine Authentifizierung hinzu!")
    print("=" * 50 + "\n")
    
    app.run(host='0.0.0.0', port=5001, debug=True)
