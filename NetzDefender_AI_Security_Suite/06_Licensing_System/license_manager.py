# 🛡️ NetzDefender AI - Zentrale Lizenz-Verwaltung
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 💰 Kommerzielles Lizenz-Management System

import hashlib
import json
import requests
import datetime
import uuid
import platform
from cryptography.fernet import Fernet
import sqlite3
import os

class LicenseManager:
    def __init__(self):
        self.license_server = "https://license.netzdefender-ai.com"
        self.local_db = "licenses.db"
        self.hardware_id = self._get_hardware_id()
        self._init_database()
    
    def _init_database(self):
        """Initialisiert lokale Lizenz-Datenbank."""
        conn = sqlite3.connect(self.local_db)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS licenses (
                license_key TEXT PRIMARY KEY,
                edition TEXT NOT NULL,
                customer_name TEXT,
                customer_email TEXT,
                activation_date TEXT,
                expiry_date TEXT,
                max_devices INTEGER,
                max_users INTEGER,
                features TEXT,
                hardware_id TEXT,
                status TEXT DEFAULT 'active'
            )
        ''')
        conn.commit()
        conn.close()
    
    def _get_hardware_id(self):
        """Generiert eindeutige Hardware-ID."""
        system_info = {
            'platform': platform.platform(),
            'processor': platform.processor(),
            'machine': platform.machine(),
            'node': platform.node()
        }
        hardware_string = json.dumps(system_info, sort_keys=True)
        return hashlib.sha256(hardware_string.encode()).hexdigest()[:16]
    
    def activate_license(self, license_key, customer_name, customer_email):
        """Aktiviert eine neue Lizenz."""
        try:
            # Online-Validierung
            response = requests.post(f"{self.license_server}/activate", {
                'license_key': license_key,
                'hardware_id': self.hardware_id,
                'customer_name': customer_name,
                'customer_email': customer_email
            }, timeout=10)
            
            if response.status_code == 200:
                license_data = response.json()
                self._store_license(license_key, license_data)
                return True, "Lizenz erfolgreich aktiviert!"
            else:
                return False, f"Aktivierung fehlgeschlagen: {response.text}"
                
        except requests.RequestException:
            # Offline-Aktivierung für Enterprise
            return self._offline_activation(license_key, customer_name, customer_email)
    
    def _offline_activation(self, license_key, customer_name, customer_email):
        """Offline-Aktivierung für Enterprise-Kunden."""
        if license_key.startswith('ENT-'):
            # Enterprise-Lizenzen können offline aktiviert werden
            license_data = {
                'edition': 'ENTERPRISE',
                'customer_name': customer_name,
                'customer_email': customer_email,
                'activation_date': datetime.datetime.now().isoformat(),
                'expiry_date': (datetime.datetime.now() + datetime.timedelta(days=365)).isoformat(),
                'max_devices': -1,
                'max_users': -1,
                'features': json.dumps({
                    'all_features': True,
                    'offline_mode': True
                })
            }
            self._store_license(license_key, license_data)
            return True, "Enterprise-Lizenz offline aktiviert!"
        
        return False, "Offline-Aktivierung nur für Enterprise-Lizenzen möglich"
    
    def _store_license(self, license_key, license_data):
        """Speichert Lizenz lokal."""
        conn = sqlite3.connect(self.local_db)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO licenses 
            (license_key, edition, customer_name, customer_email, 
             activation_date, expiry_date, max_devices, max_users, 
             features, hardware_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            license_key,
            license_data.get('edition'),
            license_data.get('customer_name'),
            license_data.get('customer_email'),
            license_data.get('activation_date'),
            license_data.get('expiry_date'),
            license_data.get('max_devices'),
            license_data.get('max_users'),
            license_data.get('features'),
            self.hardware_id,
            'active'
        ))
        conn.commit()
        conn.close()
    
    def validate_license(self, license_key):
        """Validiert eine Lizenz."""
        # Lokale Validierung
        conn = sqlite3.connect(self.local_db)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM licenses WHERE license_key = ?', (license_key,))
        license_data = cursor.fetchone()
        conn.close()
        
        if not license_data:
            return False, "Lizenz nicht gefunden"
        
        # Ablaufdatum prüfen
        expiry_date = datetime.datetime.fromisoformat(license_data[5])
        if datetime.datetime.now() > expiry_date:
            return False, "Lizenz abgelaufen"
        
        # Hardware-ID prüfen
        if license_data[9] != self.hardware_id:
            return False, "Hardware-ID stimmt nicht überein"
        
        return True, {
            'edition': license_data[1],
            'customer_name': license_data[2],
            'expiry_date': license_data[5],
            'max_devices': license_data[6],
            'max_users': license_data[7],
            'features': json.loads(license_data[8]) if license_data[8] else {}
        }
    
    def get_license_info(self, license_key):
        """Gibt Lizenz-Informationen zurück."""
        valid, info = self.validate_license(license_key)
        if valid:
            return info
        return None
    
    def deactivate_license(self, license_key):
        """Deaktiviert eine Lizenz."""
        try:
            # Online-Deaktivierung
            response = requests.post(f"{self.license_server}/deactivate", {
                'license_key': license_key,
                'hardware_id': self.hardware_id
            }, timeout=10)
            
            # Lokale Deaktivierung
            conn = sqlite3.connect(self.local_db)
            cursor = conn.cursor()
            cursor.execute('UPDATE licenses SET status = ? WHERE license_key = ?', 
                         ('deactivated', license_key))
            conn.commit()
            conn.close()
            
            return True, "Lizenz deaktiviert"
            
        except requests.RequestException:
            return False, "Deaktivierung fehlgeschlagen"

# Lizenz-Generierung für Verkauf
class LicenseGenerator:
    def __init__(self):
        self.editions = {
            'HOME': {'prefix': 'HOM', 'price_year': 29, 'price_lifetime': 99},
            'BUSINESS': {'prefix': 'BUS', 'price_month': 199, 'price_year': 1999},
            'ENTERPRISE': {'prefix': 'ENT', 'price_month': 999, 'price_year': 9999}
        }
    
    def generate_license_key(self, edition, license_type='subscription'):
        """Generiert neue Lizenz-Schlüssel."""
        if edition not in self.editions:
            raise ValueError("Ungültige Edition")
        
        prefix = self.editions[edition]['prefix']
        unique_id = str(uuid.uuid4()).replace('-', '').upper()[:12]
        type_suffix = 'S' if license_type == 'subscription' else 'P'
        
        license_key = f"{prefix}-{unique_id[:4]}-{unique_id[4:8]}-{unique_id[8:12]}-{type_suffix}"
        return license_key
    
    def create_customer_license(self, edition, customer_name, customer_email, 
                              license_type='subscription', duration_days=365):
        """Erstellt komplette Kunden-Lizenz."""
        license_key = self.generate_license_key(edition, license_type)
        
        license_data = {
            'license_key': license_key,
            'edition': edition,
            'customer_name': customer_name,
            'customer_email': customer_email,
            'license_type': license_type,
            'creation_date': datetime.datetime.now().isoformat(),
            'duration_days': duration_days,
            'max_devices': self.editions[edition].get('max_devices', -1),
            'max_users': self.editions[edition].get('max_users', -1),
            'price': self._get_price(edition, license_type, duration_days)
        }
        
        return license_data
    
    def _get_price(self, edition, license_type, duration_days):
        """Berechnet Lizenz-Preis."""
        edition_info = self.editions[edition]
        
        if license_type == 'perpetual':
            return edition_info.get('price_lifetime', 0)
        elif duration_days <= 31:
            return edition_info.get('price_month', 0)
        else:
            return edition_info.get('price_year', 0)

# Beispiel-Nutzung
if __name__ == "__main__":
    # Lizenz-Manager testen
    lm = LicenseManager()
    
    # Neue Lizenz generieren
    lg = LicenseGenerator()
    license = lg.create_customer_license(
        'BUSINESS', 
        'Max Mustermann GmbH', 
        'max@mustermann.de'
    )
    
    print(f"Neue Lizenz erstellt: {license['license_key']}")
    print(f"Edition: {license['edition']}")
    print(f"Preis: {license['price']}€")
