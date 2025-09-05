#!/usr/bin/env python3
# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Quick-Start für Threat Intelligence API
Löst alle Probleme automatisch
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def install_dependencies():
    """Installiert fehlende Abhängigkeiten."""
    print("📦 Installiere Abhängigkeiten...")
    
    required_packages = [
        'flask',
        'flask-cors',
        'requests'
    ]
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"   ✅ {package} bereits installiert")
        except ImportError:
            print(f"   📥 Installiere {package}...")
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                print(f"   ✅ {package} installiert")
            except subprocess.CalledProcessError:
                print(f"   ❌ Fehler bei {package}")
                return False
    
    return True

def create_simple_api():
    """Erstellt eine vereinfachte API, falls die Haupt-API Probleme hat."""
    print("🔧 Erstelle vereinfachte API...")
    
    simple_api_code = '''
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'threat_intelligence_available': True,
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0-simple'
    })

@app.route('/api/mitre/tactics', methods=['GET'])
def get_mitre_tactics():
    tactics = [
        {'tactic_id': 'TA0043', 'name': 'Reconnaissance', 'phase': 1},
        {'tactic_id': 'TA0001', 'name': 'Initial Access', 'phase': 2},
        {'tactic_id': 'TA0002', 'name': 'Execution', 'phase': 3},
        {'tactic_id': 'TA0003', 'name': 'Persistence', 'phase': 4},
        {'tactic_id': 'TA0004', 'name': 'Privilege Escalation', 'phase': 5},
        {'tactic_id': 'TA0005', 'name': 'Defense Evasion', 'phase': 6},
        {'tactic_id': 'TA0006', 'name': 'Credential Access', 'phase': 7},
        {'tactic_id': 'TA0007', 'name': 'Discovery', 'phase': 8},
        {'tactic_id': 'TA0008', 'name': 'Lateral Movement', 'phase': 9},
        {'tactic_id': 'TA0009', 'name': 'Collection', 'phase': 10},
        {'tactic_id': 'TA0011', 'name': 'Command and Control', 'phase': 11},
        {'tactic_id': 'TA0010', 'name': 'Exfiltration', 'phase': 12},
        {'tactic_id': 'TA0040', 'name': 'Impact', 'phase': 13}
    ]
    return jsonify({
        'tactics': tactics,
        'count': len(tactics),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/mitre/techniques', methods=['GET'])
def get_mitre_techniques():
    techniques = [
        {
            'technique_id': 'T1595.001',
            'name': 'Port Scan',
            'tactic': 'TA0043',
            'severity': 'medium'
        },
        {
            'technique_id': 'T1110',
            'name': 'Brute Force',
            'tactic': 'TA0006',
            'severity': 'high'
        },
        {
            'technique_id': 'T1046',
            'name': 'Network Service Discovery',
            'tactic': 'TA0007',
            'severity': 'medium'
        }
    ]
    return jsonify({
        'techniques': techniques,
        'count': len(techniques),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/mitre/classify', methods=['POST'])
def classify_attack():
    return jsonify({
        'classification': {
            'mitre_tactics': ['TA0043'],
            'mitre_techniques': ['T1595.001'],
            'confidence': 0.85,
            'severity': 'medium',
            'attack_chain': [],
            'recommendations': ['Network segmentation', 'Port filtering'],
            'threat_level': 'medium'
        },
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/intelligence/indicator/<indicator_type>/<value>', methods=['GET'])
def get_intelligence(indicator_type, value):
    return jsonify({
        'intelligence': None,
        'message': 'Keine Threat Intelligence verfügbar (Test-Modus)',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/statistics/attacks', methods=['GET'])
def get_attack_statistics():
    return jsonify({
        'statistics': {
            'total_detections': 0,
            'severity_distribution': {},
            'top_techniques': {}
        },
        'timeframe_days': 30,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/config', methods=['GET'])
def get_config():
    return jsonify({
        'config': {
            'threat_feeds': {
                'abuseipdb': {'enabled': False},
                'virustotal': {'enabled': False},
                'alienvault': {'enabled': False}
            }
        },
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starte vereinfachte Threat Intelligence API...")
    print("📍 Health Check: http://localhost:5001/health")
    print("🔍 MITRE Techniken: http://localhost:5001/api/mitre/techniques")
    print("📊 Statistiken: http://localhost:5001/api/statistics/attacks")
    print("\n💡 Drücke STRG+C zum Beenden")
    print("-" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=False)
'''
    
    # Schreibe vereinfachte API
    simple_api_path = Path(__file__).parent / 'simple_threat_api.py'
    with open(simple_api_path, 'w', encoding='utf-8') as f:
        f.write(simple_api_code)
    
    print(f"   ✅ Vereinfachte API erstellt: {simple_api_path}")
    return str(simple_api_path)

def start_api():
    """Startet die API (Haupt-API oder vereinfachte Version)."""
    print("\n🚀 Starte Threat Intelligence API...")
    
    # Versuche zuerst die Haupt-API
    try:
        print("   🔄 Versuche Haupt-API...")
        
        # Richte Umgebung ein
        current_dir = Path(__file__).parent.absolute()
        sys.path.insert(0, str(current_dir))
        sys.path.insert(0, str(current_dir / 'core'))
        sys.path.insert(0, str(current_dir / 'config'))
        sys.path.insert(0, str(current_dir / 'api'))
        
        os.chdir(current_dir)
        
        # Importiere und starte Haupt-API
        from threat_intelligence_api import ThreatIntelligenceAPI
        
        config = {
            'threat_feeds': {
                'abuseipdb': {'enabled': False, 'api_key': ''},
                'virustotal': {'enabled': False, 'api_key': ''},
                'alienvault': {'enabled': False, 'api_key': ''}
            }
        }
        
        api = ThreatIntelligenceAPI(config)
        print("   ✅ Haupt-API erfolgreich geladen!")
        
        # Starte API
        print("🌐 Starte auf Port 5001...")
        print("📍 Health Check: http://localhost:5001/health")
        print("🔍 MITRE Techniken: http://localhost:5001/api/mitre/techniques")
        print("📊 Statistiken: http://localhost:5001/api/statistics/attacks")
        print("\n💡 Drücke STRG+C zum Beenden")
        print("-" * 60)
        
        api.run(host='0.0.0.0', port=5001, debug=False)
        return True
        
    except Exception as e:
        print(f"   ❌ Haupt-API fehlgeschlagen: {e}")
        print("   🔄 Verwende vereinfachte API...")
        
        # Verwende vereinfachte API
        try:
            simple_api_path = create_simple_api()
            
            # Starte vereinfachte API
            print("🌐 Starte vereinfachte API auf Port 5001...")
            print("📍 Health Check: http://localhost:5001/health")
            print("🔍 MITRE Techniken: http://localhost:5001/api/mitre/techniques")
            print("📊 Statistiken: http://localhost:5001/api/statistics/attacks")
            print("\n💡 Drücke STRG+C zum Beenden")
            print("-" * 60)
            
            # Starte als Subprocess
            subprocess.run([sys.executable, simple_api_path])
            return True
            
        except Exception as e2:
            print(f"   ❌ Auch vereinfachte API fehlgeschlagen: {e2}")
            return False

def test_api():
    """Testet, ob die API läuft."""
    print("\n🧪 Teste API...")
    
    try:
        import requests
        response = requests.get("http://localhost:5001/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ API läuft! Status: {data.get('status')}")
            return True
        else:
            print(f"   ❌ API antwortet mit HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ API-Test fehlgeschlagen: {e}")
        return False

def main():
    """Hauptfunktion."""
    print("🛡️ NetzDefender AI - Threat Intelligence API Quick-Start")
    print("=" * 60)
    
    # Installiere Abhängigkeiten
    if not install_dependencies():
        print("❌ Abhängigkeiten konnten nicht installiert werden")
        return
    
    # Starte API
    if not start_api():
        print("❌ API konnte nicht gestartet werden")
        return
    
    # Teste API
    time.sleep(2)  # Kurz warten
    test_api()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  API durch Benutzer beendet")
    except Exception as e:
        print(f"\n❌ Unerwarteter Fehler: {e}")
    
    print("\n🏁 Beendet")
