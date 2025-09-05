#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Erweitertes Testskript für die Sandbox-Funktionalität
"""

import requests
import json

def test_sandbox():
    """Testet die erweiterte Sandbox-Funktionalität."""
    # Erstelle eine Testdatei mit verdächtigem Verhalten
    test_script = """
#!/usr/bin/env python3
import os
import sys
import base64
import urllib.request

# Verdächtige Aktivitäten simulieren
print("[*] Starte verdächtige Aktivitäten...")

# 1. Versuch, Systeminformationen auszulesen
print("[*] Sammle Systeminformationen...")
sys_info = {
    'platform': sys.platform,
    'cwd': os.getcwd(),
    'env': dict(os.environ)
}

# 2. Versuch, eine Datei zu erstellen
try:
    with open('suspicious_file.txt', 'w') as f:
        f.write("This is a test file created by a suspicious script.\n")
    print("[+] Datei erfolgreich erstellt")
except Exception as e:
    print(f"[-] Fehler beim Erstellen der Datei: {e}")

# 3. Versuch, eine externe Verbindung herzustellen
try:
    print("[*] Versuche, eine externe Verbindung herzustellen...")
    response = urllib.request.urlopen('http://example.com')
    print(f"[+] Externe Verbindung erfolgreich. Status: {response.status}")
except Exception as e:
    print(f"[-] Fehler bei der externen Verbindung: {e}")

print("[*] Test abgeschlossen")
"""
    
    # Sende die Datei zur Analyse
    url = "http://localhost:5005/api/security/sandbox/analyze"
    files = {'file': ('suspicious_script.py', test_script, 'text/plain')}
    
    try:
        print("Sende verdächtiges Skript zur Sandbox...")
        response = requests.post(url, files=files)
        print(f"Statuscode: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n=== Analyseergebnisse ===")
            print(f"Dateiname: {result.get('file_name')}")
            print(f"Dateigröße: {result.get('file_size')} Bytes")
            print(f"SHA-256 Hash: {result.get('file_hash')}")
            print(f"Verdächtig: {'Ja' if result.get('suspicious', False) else 'Nein'}")
            print(f"Bewertung: {result.get('score')}/100")
            
            if result.get('indicators'):
                print("\nGefundene Indikatoren:")
                for indicator in result['indicators']:
                    print(f"- {indicator}")
                    
            if result.get('execution', {}).get('output'):
                print("\nAusgabe des Skripts:")
                print(result['execution']['output'])
                
        else:
            print(f"Fehler: {response.text}")
            
    except Exception as e:
        print(f"Fehler bei der Anfrage: {str(e)}")

if __name__ == "__main__":
    test_sandbox()
