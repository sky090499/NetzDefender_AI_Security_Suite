#!/usr/bin/env python3
# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Test-Script für Threat Intelligence API
"""

import requests
import json
import time
from pathlib import Path

def test_threat_intelligence_api():
    """Testet die Threat Intelligence API."""
    
    base_url = "http://localhost:5001"
    
    print("🧪 Teste Threat Intelligence API...")
    print(f"📍 API-URL: {base_url}")
    print("-" * 50)
    
    # Test 1: Health Check
    print("1️⃣ Health Check...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {data.get('status')}")
            print(f"   🔍 Threat Intelligence verfügbar: {data.get('threat_intelligence_available')}")
            print(f"   🕐 Timestamp: {data.get('timestamp')}")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Verbindung fehlgeschlagen - API läuft nicht")
        return False
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
        return False
    
    print()
    
    # Test 2: MITRE Taktiken
    print("2️⃣ MITRE Taktiken...")
    try:
        response = requests.get(f"{base_url}/api/mitre/tactics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {data.get('count')} Taktiken gefunden")
            for tactic in data.get('tactics', [])[:3]:  # Zeige erste 3
                print(f"      • {tactic['tactic_id']}: {tactic['name']}")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    
    # Test 3: MITRE Techniken
    print("3️⃣ MITRE Techniken...")
    try:
        response = requests.get(f"{base_url}/api/mitre/techniques", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {data.get('count')} Techniken gefunden")
            for tech in data.get('techniques', [])[:3]:  # Zeige erste 3
                print(f"      • {tech['technique_id']}: {tech['name']} ({tech['severity']})")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    
    # Test 4: Angriffsklassifikation
    print("4️⃣ Angriffsklassifikation...")
    try:
        test_data = {
            "type": "port_scan",
            "source_ip": "192.168.1.100",
            "ports": [22, 80, 443, 8080, 3389],
            "volume": 150
        }
        
        response = requests.post(
            f"{base_url}/api/mitre/classify",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            classification = data.get('classification', {})
            print(f"   ✅ Klassifikation erfolgreich")
            print(f"   🔍 Konfidenz: {classification.get('confidence', 0):.2f}")
            print(f"   ⚠️  Schweregrad: {classification.get('severity', 'unknown')}")
            print(f"   🎯 Bedrohungsniveau: {classification.get('threat_level', 'unknown')}")
        else:
            print(f"   ❌ HTTP {response.status_code}")
            print(f"   📝 Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    
    # Test 5: Threat Intelligence
    print("5️⃣ Threat Intelligence...")
    try:
        response = requests.get(f"{base_url}/api/intelligence/indicator/ip/192.168.1.100", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('intelligence'):
                intel = data['intelligence']
                print(f"   ✅ Intelligence gefunden")
                print(f"   🎯 Bedrohungsniveau: {intel.get('threat_level')}")
                print(f"   📊 Konfidenz: {intel.get('confidence', 0):.2f}")
                print(f"   🔍 Quelle: {intel.get('source')}")
            else:
                print(f"   ℹ️  Keine Intelligence verfügbar (normal für Test-IP)")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    
    # Test 6: Statistiken
    print("6️⃣ Angriffsstatistiken...")
    try:
        response = requests.get(f"{base_url}/api/statistics/attacks?timeframe=30", timeout=5)
        if response.status_code == 200:
            data = response.json()
            stats = data.get('statistics', {})
            print(f"   ✅ Statistiken abgerufen")
            print(f"   📊 Gesamt-Erkennungen: {stats.get('total_detections', 0)}")
            print(f"   📅 Zeitraum: {data.get('timeframe_days')} Tage")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    
    # Test 7: Konfiguration
    print("7️⃣ Konfiguration...")
    try:
        response = requests.get(f"{base_url}/api/config", timeout=5)
        if response.status_code == 200:
            data = response.json()
            config = data.get('config', {})
            feeds = config.get('threat_feeds', {})
            print(f"   ✅ Konfiguration abgerufen")
            print(f"   🔌 Threat Feeds: {len(feeds)} konfiguriert")
            enabled_feeds = [name for name, feed in feeds.items() if feed.get('enabled')]
            print(f"   ✅ Aktivierte Feeds: {', '.join(enabled_feeds) if enabled_feeds else 'Keine'}")
        else:
            print(f"   ❌ HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fehler: {e}")
    
    print()
    print("🎉 API-Tests abgeschlossen!")
    return True

def start_api_if_needed():
    """Startet die API, falls sie nicht läuft."""
    print("🚀 Prüfe API-Status...")
    
    try:
        response = requests.get("http://localhost:5001/health", timeout=2)
        if response.status_code == 200:
            print("✅ API läuft bereits")
            return True
    except:
        pass
    
    print("⚠️  API läuft nicht - starte sie...")
    
    try:
        # Importiere und starte API
        import sys
        from pathlib import Path
        
        # Füge den API-Pfad hinzu
        api_path = Path(__file__).parent / 'api'
        sys.path.append(str(api_path))
        
        from threat_intelligence_api import create_threat_intelligence_api
        
        # Erstelle API-Instanz
        config = {
            'threat_feeds': {
                'abuseipdb': {'enabled': False},
                'virustotal': {'enabled': False},
                'alienvault': {'enabled': False}
            }
        }
        
        api = create_threat_intelligence_api(config)
        
        # Starte API in separatem Thread
        import threading
        api_thread = threading.Thread(target=api.run, daemon=True)
        api_thread.start()
        
        # Warte kurz, bis API startet
        print("⏳ Warte auf API-Start...")
        time.sleep(3)
        
        # Teste API
        try:
            response = requests.get("http://localhost:5001/health", timeout=5)
            if response.status_code == 200:
                print("✅ API erfolgreich gestartet!")
                return True
            else:
                print("❌ API-Start fehlgeschlagen")
                return False
        except:
            print("❌ API-Start fehlgeschlagen")
            return False
            
    except Exception as e:
        print(f"❌ Fehler beim API-Start: {e}")
        return False

if __name__ == "__main__":
    print("🛡️ NetzDefender AI - Threat Intelligence API Test")
    print("=" * 60)
    
    # Starte API, falls nötig
    if start_api_if_needed():
        # Führe Tests durch
        test_threat_intelligence_api()
    else:
        print("❌ API konnte nicht gestartet werden")
        print("💡 Starte NetzDefender AI mit: python main.py")
    
    print("\n" + "=" * 60)
    print("🏁 Test beendet")
