#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Einfaches Testskript für die Sandbox-Funktionalität
"""

import requests
import json

def test_sandbox():
    """Testet die grundlegende Sandbox-Funktionalität."""
    # Erstelle eine einfache Testdatei
    test_script = """
#!/usr/bin/env python3
print("Hello from sandbox test!")
"""
    
    # Sende die Datei zur Analyse
    url = "http://localhost:5005/api/security/sandbox/analyze"
    files = {'file': ('test_script.py', test_script, 'text/plain')}
    
    try:
        print("Sende Testdatei zur Sandbox...")
        response = requests.post(url, files=files)
        print(f"Statuscode: {response.status_code}")
        
        if response.status_code == 200:
            print("Antwort:")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print(f"Fehler: {response.text}")
            
    except Exception as e:
        print(f"Fehler bei der Anfrage: {str(e)}")

if __name__ == "__main__":
    test_sandbox()
