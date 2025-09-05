#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Testet die Anomalie-Erkennung der Verhaltensanalyse-API
"""

import requests
import json

def test_anomaly_detection():
    """Testet die Erkennung von anomalem Verhalten."""
    url = "http://localhost:5005/api/security/analyze/behavior"
    
    # Testdaten für normales Verhalten
    normal_data = {
        "features": {
            "cpu_usage": 30.5,
            "memory_usage": 45.2,
            "network_connections": 5,
            "file_operations": 8,
            "process_count": 45,
            "disk_io": 20.0,
            "network_throughput": 25.0,
            "user_sessions": 2
        }
    }
    
    # Testdaten für anomales Verhalten
    anomaly_data = {
        "features": {
            "cpu_usage": 99.9,
            "memory_usage": 95.5,
            "network_connections": 150,
            "file_operations": 200,
            "process_count": 250,
            "disk_io": 98.5,
            "network_throughput": 99.0,
            "user_sessions": 20
        }
    }
    
    def send_request(data, description):
        """Sendet eine Anfrage an die API und gibt das Ergebnis aus."""
        try:
            response = requests.post(url, json=data)
            result = response.json()
            
            print(f"\n=== {description} ===")
            print(f"Statuscode: {response.status_code}")
            print(f"Anomalie erkannt: {result.get('is_anomaly')}")
            print(f"Anomalie-Score: {result.get('anomaly_score'):.4f}")
            
            # Zeige die wichtigsten Features an
            print("\nWichtigste Merkmale:")
            features = result.get('features', {})
            for key, value in features.items():
                print(f"  - {key}: {value}")
                
        except Exception as e:
            print(f"Fehler bei der Anfrage ({description}): {str(e)}")
    
    # Normales Verhalten testen
    send_request(normal_data, "Normales Verhalten")
    
    # Anomales Verhalten testen
    send_request(anomaly_data, "Anomales Verhalten")

if __name__ == "__main__":
    test_anomaly_detection()
