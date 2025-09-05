import requests
import json
from tabulate import tabulate

# Basis-URL der API
BASE_URL = 'http://localhost:5000/api/network/zones'

def print_response(response):
    """Gibt die API-Antwort formatiert aus"""
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print("Response:")
        if isinstance(data, list):
            print(tabulate(data, headers='keys', tablefmt='grid'))
        else:
            print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Kein JSON in der Antwort: {response.text}")
    print("-" * 80)

def test_get_all_zones():
    """Testet das Abrufen aller Netzwerkzonen"""
    print("=== Teste GET /api/network/zones ===")
    response = requests.get(BASE_URL)
    print_response(response)
    return response.json() if response.status_code == 200 else None

def test_get_single_zone(zone_id):
    """Testet das Abrufen einer einzelnen Netzwerkzone"""
    print(f"=== Teste GET /api/network/zones/{zone_id} ===")
    response = requests.get(f"{BASE_URL}/{zone_id}")
    print_response(response)
    return response.json() if response.status_code == 200 else None

def test_create_zone():
    """Testet das Erstellen einer neuen Netzwerkzone"""
    print("=== Teste POST /api/network/zones ===")
    new_zone = {
        'name': 'Test-Zone',
        'description': 'Test-Netzwerkzone',
        'vlan_id': 40,
        'ip_range': '10.0.40.0/24',
        'gateway': '10.0.40.1',
        'subnet_mask': '255.255.255.0',
        'is_active': True
    }
    response = requests.post(BASE_URL, json=new_zone)
    print_response(response)
    return response.json() if response.status_code == 201 else None

def test_update_zone(zone_id):
    """Testet das Aktualisieren einer Netzwerkzone"""
    print(f"=== Teste PUT /api/network/zones/{zone_id} ===")
    update_data = {
        'description': 'Aktualisierte Test-Netzwerkzone',
        'is_active': False
    }
    response = requests.put(f"{BASE_URL}/{zone_id}", json=update_data)
    print_response(response)
    return response.json() if response.status_code == 200 else None

def test_delete_zone(zone_id):
    """Testet das Löschen einer Netzwerkzone"""
    print(f"=== Teste DELETE /api/network/zones/{zone_id} ===")
    response = requests.delete(f"{BASE_URL}/{zone_id}")
    print_response(response)
    return response.status_code == 200

def main():
    # 1. Alle Zonen abrufen
    zones = test_get_all_zones()
    
    if zones and len(zones) > 0:
        # 2. Erste Zone abrufen
        first_zone_id = zones[0]['id']
        test_get_single_zone(first_zone_id)
    
    # 3. Neue Zone erstellen
    new_zone = test_create_zone()
    
    if new_zone and 'zone_id' in new_zone:
        new_zone_id = new_zone['zone_id']
        
        # 4. Erstellte Zone abrufen
        test_get_single_zone(new_zone_id)
        
        # 5. Zone aktualisieren
        test_update_zone(new_zone_id)
        
        # 6. Aktualisierte Zone abrufen
        test_get_single_zone(new_zone_id)
        
        # 7. Zone löschen
        test_delete_zone(new_zone_id)
        
        # 8. Versuchen, gelöschte Zone abzurufen (sollte fehlschlagen)
        test_get_single_zone(new_zone_id)
    
    # 9. Erneut alle Zonen abrufen
    test_get_all_zones()

if __name__ == '__main__':
    main()
