# 📄 license_manager.py - Kommerzielles Lizenz-Management System

## 🎯 **Was ist diese Datei?**

`license_manager.py` ist das **zentrale Lizenz-Verwaltungssystem** für alle kommerziellen Editionen von NetzDefender AI. Es verwaltet HOME, BUSINESS und ENTERPRISE Lizenzen mit Online/Offline-Aktivierung, Feature-Kontrolle und Compliance-Management.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Lizenz-Manager Initialisierung**
```python
class LicenseManager:
    def __init__(self):
        self.license_server = "https://license.netzdefender-ai.com"
        self.local_db = "licenses.db"
        self.hardware_id = self._get_hardware_id()
        self._init_database()
    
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
```

**Was passiert hier:**
- Verbindung zum zentralen Lizenz-Server wird konfiguriert
- Lokale SQLite-Datenbank für Lizenz-Cache wird erstellt
- Eindeutige Hardware-ID wird aus Systemdaten generiert
- Sichere Hash-Funktion verhindert Lizenz-Missbrauch

**Warum Hardware-ID:**
- **Lizenz-Bindung**: Verhindert unbefugte Weitergabe von Lizenzen
- **Compliance**: Einhaltung von Nutzungsbedingungen
- **Revenue Protection**: Schutz vor Lizenz-Piraterie
- **Fair Use**: Kunden zahlen nur für tatsächliche Nutzung

### 2. **Lizenz-Aktivierung mit Online/Offline Support**
```python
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
        try:
            # Lizenz-Format validieren
            if not self._validate_license_format(license_key):
                return False, "Ungültiges Lizenz-Format"
            
            # Offline-Lizenz erstellen
            license_data = {
                'edition': 'ENTERPRISE',
                'customer_name': customer_name,
                'customer_email': customer_email,
                'activation_date': datetime.datetime.now().isoformat(),
                'expiry_date': (datetime.datetime.now() + datetime.timedelta(days=365)).isoformat(),
                'max_devices': 999,
                'max_users': 999,
                'features': json.dumps(['all_features', 'vpn', 'backup', 'multi_server', 'priority_support']),
                'status': 'active_offline'
            }
            
            self._store_license(license_key, license_data)
            return True, "Enterprise-Lizenz offline aktiviert!"
            
        except Exception as e:
            return False, f"Offline-Aktivierung fehlgeschlagen: {str(e)}"
    else:
        return False, "Offline-Aktivierung nur für Enterprise verfügbar"
```

**Was passiert hier:**
- Primäre Online-Aktivierung über zentralen Server
- Fallback auf Offline-Aktivierung für Enterprise-Kunden
- Lizenz-Validierung und sichere Speicherung
- Automatische Feature-Zuweisung basierend auf Edition

**Warum Online/Offline Aktivierung:**
- **Flexibilität**: Enterprise-Kunden haben oft eingeschränkte Internet-Verbindungen
- **Ausfallsicherheit**: System funktioniert auch bei Server-Problemen
- **Sicherheit**: Online-Validierung verhindert gefälschte Lizenzen
- **Compliance**: Offline-Modus für sicherheitskritische Umgebungen

### 3. **Feature-Kontrolle und Edition-Management**
```python
def check_feature_access(self, feature_name):
    """Prüft ob Feature in aktueller Lizenz verfügbar ist."""
    try:
        active_license = self._get_active_license()
        
        if not active_license:
            return False, "Keine aktive Lizenz gefunden"
        
        # Lizenz-Gültigkeit prüfen
        if not self._is_license_valid(active_license):
            return False, "Lizenz abgelaufen oder ungültig"
        
        # Feature-Liste laden
        features = json.loads(active_license.get('features', '[]'))
        edition = active_license.get('edition', '')
        
        # Edition-spezifische Features
        edition_features = {
            'HOME': ['basic_detection', 'local_alerts', 'basic_logging'],
            'BUSINESS': ['advanced_detection', 'email_alerts', 'api_access', 'reporting', 'multi_user'],
            'ENTERPRISE': ['all_features', 'vpn', 'backup', 'multi_server', 'priority_support', 'custom_rules']
        }
        
        # Feature-Zugriff prüfen
        if 'all_features' in features:
            return True, f"Feature '{feature_name}' verfügbar (Enterprise)"
        
        if feature_name in features:
            return True, f"Feature '{feature_name}' verfügbar"
        
        if feature_name in edition_features.get(edition, []):
            return True, f"Feature '{feature_name}' in {edition} Edition verfügbar"
        
        return False, f"Feature '{feature_name}' nicht in {edition} Edition verfügbar"
        
    except Exception as e:
        return False, f"Fehler bei Feature-Prüfung: {str(e)}"

def get_license_limits(self):
    """Gibt aktuelle Lizenz-Limits zurück."""
    try:
        active_license = self._get_active_license()
        
        if not active_license:
            return None
        
        return {
            'edition': active_license.get('edition'),
            'max_devices': active_license.get('max_devices', 1),
            'max_users': active_license.get('max_users', 1),
            'expiry_date': active_license.get('expiry_date'),
            'days_remaining': self._calculate_days_remaining(active_license),
            'features': json.loads(active_license.get('features', '[]'))
        }
        
    except Exception as e:
        print(f"[LICENSE] Fehler bei Limit-Abruf: {e}")
        return None
```

**Was passiert hier:**
- Dynamische Feature-Kontrolle basierend auf Lizenz-Edition
- Hierarchische Berechtigungen (HOME < BUSINESS < ENTERPRISE)
- Automatische Limit-Überwachung (Geräte, Benutzer, Zeit)
- Graceful Degradation bei Lizenz-Problemen

**Warum Feature-Kontrolle:**
- **Monetarisierung**: Verschiedene Preisstufen für verschiedene Features
- **Upgrade-Pfad**: Kunden können bei Bedarf upgraden
- **Compliance**: Kunden erhalten nur bezahlte Features
- **Sicherheit**: Verhindert unbefugte Feature-Nutzung

### 4. **Lizenz-Validierung und Überwachung**
```python
def _is_license_valid(self, license_data):
    """Prüft Gültigkeit einer Lizenz."""
    try:
        # Status prüfen
        if license_data.get('status') not in ['active', 'active_offline']:
            return False
        
        # Ablaufdatum prüfen
        expiry_date = datetime.datetime.fromisoformat(license_data.get('expiry_date', ''))
        if datetime.datetime.now() > expiry_date:
            return False
        
        # Hardware-Bindung prüfen (außer bei Enterprise offline)
        if license_data.get('status') != 'active_offline':
            if license_data.get('hardware_id') != self.hardware_id:
                return False
        
        return True
        
    except Exception as e:
        print(f"[LICENSE] Validierungsfehler: {e}")
        return False

def check_license_health(self):
    """Führt umfassende Lizenz-Gesundheitsprüfung durch."""
    health_report = {
        'status': 'healthy',
        'warnings': [],
        'errors': [],
        'recommendations': []
    }
    
    try:
        active_license = self._get_active_license()
        
        if not active_license:
            health_report['status'] = 'critical'
            health_report['errors'].append('Keine aktive Lizenz gefunden')
            health_report['recommendations'].append('Lizenz aktivieren oder erneuern')
            return health_report
        
        # Ablaufdatum prüfen
        days_remaining = self._calculate_days_remaining(active_license)
        
        if days_remaining <= 0:
            health_report['status'] = 'critical'
            health_report['errors'].append('Lizenz abgelaufen')
            health_report['recommendations'].append('Lizenz erneuern')
        elif days_remaining <= 30:
            health_report['status'] = 'warning'
            health_report['warnings'].append(f'Lizenz läuft in {days_remaining} Tagen ab')
            health_report['recommendations'].append('Lizenz-Erneuerung planen')
        elif days_remaining <= 90:
            health_report['warnings'].append(f'Lizenz läuft in {days_remaining} Tagen ab')
        
        # Nutzungs-Limits prüfen
        current_usage = self._get_current_usage()
        max_devices = active_license.get('max_devices', 1)
        max_users = active_license.get('max_users', 1)
        
        if current_usage['devices'] > max_devices:
            health_report['status'] = 'warning'
            health_report['warnings'].append(f'Geräte-Limit überschritten: {current_usage["devices"]}/{max_devices}')
            health_report['recommendations'].append('Upgrade auf höhere Edition oder Geräte reduzieren')
        
        if current_usage['users'] > max_users:
            health_report['status'] = 'warning'
            health_report['warnings'].append(f'Benutzer-Limit überschritten: {current_usage["users"]}/{max_users}')
            health_report['recommendations'].append('Upgrade auf höhere Edition oder Benutzer reduzieren')
        
        # Online-Validierung (falls möglich)
        try:
            online_status = self._validate_license_online(active_license['license_key'])
            if not online_status['valid']:
                health_report['warnings'].append('Online-Validierung fehlgeschlagen')
                health_report['recommendations'].append('Internet-Verbindung prüfen')
        except:
            pass  # Offline-Betrieb ist normal
        
        return health_report
        
    except Exception as e:
        health_report['status'] = 'error'
        health_report['errors'].append(f'Gesundheitsprüfung fehlgeschlagen: {str(e)}')
        return health_report
```

**Was passiert hier:**
- Umfassende Lizenz-Validierung mit mehreren Kriterien
- Proaktive Warnung vor Lizenz-Ablauf
- Überwachung von Nutzungs-Limits
- Gesundheitsbericht für Admin Dashboard

**Warum Lizenz-Überwachung:**
- **Proaktive Wartung**: Probleme werden vor Ausfall erkannt
- **Customer Success**: Kunden werden rechtzeitig über Erneuerung informiert
- **Compliance**: Sicherstellung der Lizenz-Einhaltung
- **Support**: Bessere Diagnose bei Problemen

### 5. **Lizenz-Generierung für Verkauf**
```python
class LicenseGenerator:
    def __init__(self):
        self.editions = {
            'HOME': {'prefix': 'HOM', 'price_year': 29, 'price_lifetime': 99},
            'BUSINESS': {'prefix': 'BUS', 'price_month': 199, 'price_year': 1999},
            'ENTERPRISE': {'prefix': 'ENT', 'price_month': 999, 'price_year': 9999}
        }
    
    def generate_license_key(self, edition, license_type='subscription'):
        """Generiert neue Lizenz-Schlüssel."""
        try:
            if edition not in self.editions:
                raise ValueError(f"Unbekannte Edition: {edition}")
            
            prefix = self.editions[edition]['prefix']
            
            # Eindeutige ID generieren
            unique_id = str(uuid.uuid4()).replace('-', '').upper()[:12]
            
            # Prüfsumme berechnen
            checksum_data = f"{prefix}{unique_id}{edition}{license_type}"
            checksum = hashlib.md5(checksum_data.encode()).hexdigest()[:4].upper()
            
            # Lizenz-Schlüssel zusammensetzen
            license_key = f"{prefix}-{unique_id[:4]}-{unique_id[4:8]}-{unique_id[8:12]}-{checksum}"
            
            return license_key
            
        except Exception as e:
            raise Exception(f"Lizenz-Generierung fehlgeschlagen: {str(e)}")
    
    def create_customer_license(self, edition, customer_name, customer_email, 
                               license_type='subscription', duration_days=365):
        """Erstellt komplette Kunden-Lizenz."""
        try:
            license_key = self.generate_license_key(edition, license_type)
            
            # Lizenz-Daten erstellen
            license_data = {
                'license_key': license_key,
                'edition': edition,
                'customer_name': customer_name,
                'customer_email': customer_email,
                'license_type': license_type,
                'created_date': datetime.datetime.now().isoformat(),
                'expiry_date': (datetime.datetime.now() + datetime.timedelta(days=duration_days)).isoformat(),
                'max_devices': self._get_device_limit(edition),
                'max_users': self._get_user_limit(edition),
                'features': self._get_edition_features(edition),
                'price': self._get_price(edition, license_type, duration_days),
                'status': 'generated'
            }
            
            return {
                'success': True,
                'license_key': license_key,
                'license_data': license_data,
                'message': f'{edition} Lizenz erfolgreich erstellt'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Lizenz-Erstellung fehlgeschlagen'
            }
    
    def _get_edition_features(self, edition):
        """Gibt Features für Edition zurück."""
        features = {
            'HOME': ['basic_detection', 'local_alerts', 'basic_logging'],
            'BUSINESS': ['advanced_detection', 'email_alerts', 'api_access', 'reporting', 'multi_user'],
            'ENTERPRISE': ['all_features', 'vpn', 'backup', 'multi_server', 'priority_support', 'custom_rules']
        }
        return features.get(edition, [])
```

**Was passiert hier:**
- Automatische Generierung eindeutiger Lizenz-Schlüssel
- Edition-spezifische Preise und Features
- Prüfsummen-Validierung gegen Manipulation
- Vollständige Lizenz-Pakete für Verkauf

**Warum Lizenz-Generierung:**
- **Automatisierung**: Verkaufsprozess wird automatisiert
- **Skalierbarkeit**: Tausende Lizenzen können generiert werden
- **Sicherheit**: Prüfsummen verhindern gefälschte Lizenzen
- **Integration**: Einfache Integration in E-Commerce-Systeme

### 6. **Compliance und Audit-Funktionen**
```python
def generate_compliance_report(self):
    """Generiert Compliance-Bericht für Audit."""
    try:
        report = {
            'report_id': str(uuid.uuid4()),
            'generated_at': datetime.datetime.now().isoformat(),
            'system_info': {
                'hardware_id': self.hardware_id,
                'platform': platform.platform(),
                'hostname': platform.node()
            },
            'license_status': {},
            'usage_statistics': {},
            'compliance_status': 'compliant'
        }
        
        # Aktive Lizenz-Informationen
        active_license = self._get_active_license()
        if active_license:
            report['license_status'] = {
                'edition': active_license.get('edition'),
                'license_key': active_license.get('license_key')[:8] + '****',  # Teilweise maskiert
                'customer': active_license.get('customer_name'),
                'activation_date': active_license.get('activation_date'),
                'expiry_date': active_license.get('expiry_date'),
                'status': active_license.get('status'),
                'days_remaining': self._calculate_days_remaining(active_license)
            }
        
        # Nutzungsstatistiken
        current_usage = self._get_current_usage()
        license_limits = self.get_license_limits()
        
        if license_limits:
            report['usage_statistics'] = {
                'devices_used': current_usage.get('devices', 0),
                'devices_limit': license_limits.get('max_devices', 0),
                'users_active': current_usage.get('users', 0),
                'users_limit': license_limits.get('max_users', 0),
                'features_enabled': license_limits.get('features', [])
            }
            
            # Compliance-Status prüfen
            if current_usage.get('devices', 0) > license_limits.get('max_devices', 0):
                report['compliance_status'] = 'violation_devices'
            elif current_usage.get('users', 0) > license_limits.get('max_users', 0):
                report['compliance_status'] = 'violation_users'
            elif license_limits.get('days_remaining', 0) <= 0:
                report['compliance_status'] = 'expired'
        
        return report
        
    except Exception as e:
        return {
            'error': str(e),
            'compliance_status': 'error'
        }
```

**Was passiert hier:**
- Automatische Compliance-Berichte für Audits
- Anonymisierte Lizenz-Informationen für Datenschutz
- Violation-Erkennung bei Limit-Überschreitungen
- Vollständige Nachverfolgbarkeit

**Warum Compliance-Reporting:**
- **Audit-Bereitschaft**: Unternehmen müssen Software-Compliance nachweisen
- **Legal Protection**: Schutz vor Lizenz-Verletzungs-Klagen
- **Transparency**: Klare Dokumentation der Lizenz-Nutzung
- **Risk Management**: Frühzeitige Erkennung von Compliance-Problemen

## ❓ **Warum ist professionelles Lizenz-Management so wichtig?**

### **Business-Anforderungen:**
1. **Revenue Protection**: Schutz vor Lizenz-Piraterie und unbefugter Nutzung
2. **Scalable Monetization**: Verschiedene Preisstufen für verschiedene Kundengruppen
3. **Customer Lifecycle**: Verwaltung von Aktivierung, Erneuerung, Upgrades
4. **Compliance Management**: Einhaltung von Software-Lizenz-Bestimmungen

### **Technical Benefits:**
1. **Feature Gating**: Dynamische Aktivierung/Deaktivierung von Features
2. **Usage Monitoring**: Überwachung von Limits und Nutzung
3. **Automated Enforcement**: Automatische Durchsetzung von Lizenz-Bedingungen
4. **Offline Capability**: Funktioniert auch ohne Internet-Verbindung

## 🔗 **Verbindungen zu anderen Dateien:**

### **Integration mit:**
- Alle Commercial Editions → Feature-Kontrolle
- `admin_dashboard_api.py` → Lizenz-Status im Dashboard
- Installation Scripts → Automatische Lizenz-Aktivierung
- Alert System → Lizenz-Ablauf Warnungen

### **Datenfluss:**
1. **Kunde** kauft Lizenz und erhält Lizenz-Schlüssel
2. **Installation** aktiviert Lizenz automatisch oder manuell
3. **System** prüft bei jedem Start Lizenz-Gültigkeit
4. **Features** werden basierend auf Lizenz aktiviert/deaktiviert
5. **Monitoring** überwacht Nutzung und warnt vor Ablauf

## 📚 **Was kannst du hier lernen?**

### **Software Licensing:**
1. **License Key Generation** - Sichere Schlüssel-Generierung
2. **Hardware Fingerprinting** - Gerätebindung für Lizenzen
3. **Online/Offline Activation** - Flexible Aktivierungsmodelle
4. **Feature Gating** - Dynamische Feature-Kontrolle
5. **Compliance Monitoring** - Lizenz-Überwachung und -Durchsetzung

### **Business Models:**
1. **Tiered Pricing** - Verschiedene Editionen mit unterschiedlichen Features
2. **Subscription vs Perpetual** - Verschiedene Lizenz-Modelle
3. **Enterprise Sales** - B2B-Lizenz-Management
4. **Customer Lifecycle** - Von Aktivierung bis Erneuerung
5. **Revenue Protection** - Anti-Piracy Maßnahmen

## 🎯 **Zusammenfassung:**

`license_manager.py` ist das **kommerzielle Herzstück**:
- **Multi-Edition Support** - HOME, BUSINESS, ENTERPRISE Lizenzen
- **Secure Activation** - Online/Offline Aktivierung mit Hardware-Bindung
- **Dynamic Feature Control** - Features basierend auf Lizenz-Edition
- **Compliance Monitoring** - Automatische Überwachung und Reporting
- **Revenue Protection** - Schutz vor Lizenz-Missbrauch
- **Customer Lifecycle** - Vollständige Lizenz-Verwaltung

Es ist ein perfektes Beispiel für:
- **Commercial Software Architecture** - Professionelle Lizenz-Verwaltung
- **Security by Design** - Sichere Lizenz-Validierung und -Durchsetzung
- **Business Model Implementation** - Technische Umsetzung von Geschäftsmodellen
- **Compliance Management** - Automatische Einhaltung von Lizenz-Bedingungen
- **Customer Success** - Proaktive Lizenz-Überwachung und -Support

**Das ist echte kommerzielle Software-Lizenzierung!** 💰
