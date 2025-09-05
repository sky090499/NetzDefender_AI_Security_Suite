#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Testskript für die Sandbox-Funktionalität
"""

import os
import requests
import json
from pathlib import Path

def test_sandbox_analysis():
    """Testet die Sandbox-Analyse mit einer Testdatei."""
    url = "http://localhost:5005/api/security/sandbox/analyze"
    
    # Erstelle eine einfache Testdatei
    test_file_path = Path("test_script.py")
    with open(test_file_path, "w") as f:
        f.write("""#!/usr/bin/env python3
# Harmloses Testskript
print("Hello, this is a test script!")
""")
    
    try:
        # Sende die Datei zur Analyse
        with open(test_file_path, "rb") as f:
            files = {"file": ("test_script.py", f, "text/plain")}
            response = requests.post(url, files=files)
        
        # Zeige die Antwort
        print("Statuscode:", response.status_code)
        print("Antwort:", json.dumps(response.json(), indent=2, ensure_ascii=False))
        
    except Exception as e:
        print("Fehler bei der Anfrage:", str(e))
    finally:
        # Aufräumen
        if test_file_path.exists():
            test_file_path.unlink()

def test_sandbox_status():
    """Testet den Status-Endpunkt der Sandbox."""
    url = "http://localhost:5005/api/security/sandbox/status"
    
    try:
        response = requests.get(url)
        print("\n=== Sandbox Status ===")
        print(f"Statuscode: {response.status_code}")
        print(f"Antwort: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"Fehler beim Abrufen des Sandbox-Status: {str(e)}")

if __name__ == "__main__":
    print("=== Teste Sandbox-Analyse ===")
    test_sandbox_analysis()
    
    print("\n=== Teste Sandbox-Status ===")
    test_sandbox_status()
