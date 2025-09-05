#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Testskript für die Verhaltensanalyse-API
"""

import requests
import json

def test_behavioral_analysis():
    """Testet die Verhaltensanalyse-API."""
    url = "http://localhost:5005/api/security/analyze/behavior"
    
    # Testdaten
    data = {
        "features": {
            "cpu_usage": 85.5,
            "memory_usage": 45.2,
            "network_connections": 12,
            "file_operations": 15,
            "process_count": 60,
            "disk_io": 75.0,
            "network_throughput": 80.0,
            "user_sessions": 3
        }
    }
    
    try:
        # Sende Anfrage an die API
        response = requests.post(url, json=data)
        
        # Zeige die Antwort
        print("Statuscode:", response.status_code)
        print("Antwort:", json.dumps(response.json(), indent=2, ensure_ascii=False))
        
    except Exception as e:
        print("Fehler bei der Anfrage:", str(e))

if __name__ == "__main__":
    test_behavioral_analysis()
