# 📄 vpn_manager.py - Enterprise VPN-Server System

## 🎯 **Was ist diese Datei?**

`vpn_manager.py` ist das **integrierte VPN-System** der NetzDefender AI ENTERPRISE Edition. Es stellt einen vollständigen OpenVPN-Server bereit, der nahtlos in das Sicherheitssystem integriert ist.

## 🔍 **Was passiert in dieser Datei?**

### 1. **VPN-Server Initialisierung**
```python
class EnterpriseVPNManager:
    def __init__(self, config):
        self.config = config
        self.vpn_config_path = "vpn_configs"
        self.client_configs = {}
        self.active_connections = {}
        self.vpn_server_running = False
        self.server_port = config.get('vpn_port', 1194)
        self.server_ip = config.get('vpn_server_ip', '10.8.0.1')
        self.client_network = config.get('vpn_client_network', '10.8.0.0/24')
```

**Was passiert hier:**
- VPN-Server wird als Klasse definiert
- Konfigurationspfade werden gesetzt
- Client-Verwaltung wird initialisiert
- Netzwerk-Parameter werden konfiguriert

**Warum VPN-Integration:**
- **Sicherer Zugang**: Verschlüsselter Remote-Zugang zum Netzwerk
- **Enterprise-Feature**: Große Unternehmen brauchen VPN
- **Zentrale Verwaltung**: Ein System für Sicherheit + VPN
- **Kosteneffizienz**: Keine separate VPN-Lösung nötig

### 2. **OpenVPN Server-Konfiguration**
```python
def _create_server_config(self):
    """Erstellt OpenVPN Server-Konfiguration."""
    server_config = f"""
# NetzDefender AI Enterprise VPN Server
port {self.server_port}
proto udp
dev tun

# Zertifikate und Schlüssel
ca ca.crt
cert server.crt
key server.key
dh dh.pem
tls-auth ta.key 0

# Netzwerk-Konfiguration
server {self.client_network.split('/')[0]} {self._get_netmask()}
ifconfig-pool-persist ipp.txt

# Client-Konfiguration
push "redirect-gateway def1 bypass-dhcp"
push "dhcp-option DNS 8.8.8.8"
push "dhcp-option DNS 8.8.4.4"

# Sicherheit
cipher AES-256-CBC
auth SHA256
tls-version-min 1.2
"""
```

**Was passiert hier:**
- OpenVPN-Konfigurationsdatei wird generiert
- Sicherheitsparameter werden gesetzt (AES-256, SHA256)
- Netzwerk-Routing wird konfiguriert
- DNS-Server werden zugewiesen

**Warum OpenVPN:**
- **Industriestandard**: Bewährte, sichere VPN-Technologie
- **Flexibel**: Unterstützt verschiedene Betriebssysteme
- **Sicher**: Starke Verschlüsselung und Authentifizierung
- **Open Source**: Transparente, überprüfbare Sicherheit

### 3. **Automatische Zertifikat-Generierung**
```python
def _generate_certificates(self):
    """Generiert PKI-Zertifikate für VPN."""
    cert_dir = os.path.join(self.vpn_config_path, "certs")
    os.makedirs(cert_dir, exist_ok=True)
    
    # Certificate Authority (CA) erstellen
    if not os.path.exists(os.path.join(cert_dir, "ca.crt")):
        ca_commands = [
            "openssl genrsa -out ca.key 4096",
            "openssl req -new -x509 -days 3650 -key ca.key -out ca.crt -subj '/CN=NetzDefender-CA'"
        ]
        
        for cmd in ca_commands:
            subprocess.run(cmd.split(), cwd=cert_dir, check=True)
    
    # Server-Zertifikat erstellen
    if not os.path.exists(os.path.join(cert_dir, "server.crt")):
        server_commands = [
            "openssl genrsa -out server.key 4096",
            "openssl req -new -key server.key -out server.csr -subj '/CN=NetzDefender-Server'",
            "openssl x509 -req -days 3650 -in server.csr -CA ca.crt -CAkey ca.key -out server.crt -CAcreateserial"
        ]
        
        for cmd in server_commands:
            subprocess.run(cmd.split(), cwd=cert_dir, check=True)
    
    # Diffie-Hellman Parameter generieren
    dh_file = os.path.join(cert_dir, "dh.pem")
    if not os.path.exists(dh_file):
        subprocess.run(["openssl", "dhparam", "-out", "dh.pem", "2048"], cwd=cert_dir, check=True)
```

**Was passiert hier:**
- Certificate Authority (CA) wird erstellt
- Server-Zertifikat wird generiert
- Diffie-Hellman Parameter für Perfect Forward Secrecy
- Alle Zertifikate werden automatisch erstellt

**Warum PKI (Public Key Infrastructure):**
- **Sicherheit**: Starke kryptographische Authentifizierung
- **Trust**: Clients vertrauen nur autorisierten Servern
- **Perfect Forward Secrecy**: Alte Sessions bleiben sicher
- **Automatisierung**: Keine manuelle Zertifikat-Verwaltung

### 4. **Client-Management System**
```python
def create_client_config(self, client_name, client_email=None):
    """Erstellt Konfiguration für neuen VPN-Client."""
    try:
        cert_dir = os.path.join(self.vpn_config_path, "certs")
        client_dir = os.path.join(self.vpn_config_path, "clients", client_name)
        os.makedirs(client_dir, exist_ok=True)
        
        # Client-Zertifikat generieren
        client_key = os.path.join(client_dir, f"{client_name}.key")
        client_crt = os.path.join(client_dir, f"{client_name}.crt")
        client_csr = os.path.join(client_dir, f"{client_name}.csr")
        
        if not os.path.exists(client_crt):
            # Private Key generieren
            subprocess.run([
                "openssl", "genrsa", "-out", client_key, "4096"
            ], check=True)
            
            # Certificate Signing Request
            subprocess.run([
                "openssl", "req", "-new", "-key", client_key, 
                "-out", client_csr, "-subj", f"/CN={client_name}"
            ], check=True)
            
            # Zertifikat signieren
            subprocess.run([
                "openssl", "x509", "-req", "-days", "3650",
                "-in", client_csr, "-CA", os.path.join(cert_dir, "ca.crt"),
                "-CAkey", os.path.join(cert_dir, "ca.key"),
                "-out", client_crt, "-CAcreateserial"
            ], check=True)
        
        # Client-Konfigurationsdatei erstellen
        client_config = self._generate_client_config(client_name)
        
        # Client in Datenbank registrieren
        self.client_configs[client_name] = {
            "name": client_name,
            "email": client_email,
            "created": datetime.now().isoformat(),
            "status": "active",
            "config_file": os.path.join(client_dir, f"{client_name}.ovpn")
        }
        
        return {
            "success": True,
            "client_name": client_name,
            "config_file": client_config,
            "message": "Client erfolgreich erstellt"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Fehler bei Client-Erstellung"
        }
```

**Was passiert hier:**
- Individuelle Zertifikate für jeden Client werden erstellt
- Client-Konfigurationsdatei wird generiert
- Client wird in interner Datenbank registriert
- Vollständige .ovpn Datei wird bereitgestellt

**Warum individueller Client-Management:**
- **Sicherheit**: Jeder Client hat eigene Zertifikate
- **Nachverfolgbarkeit**: Wer hat wann Zugang
- **Widerruf**: Einzelne Clients können gesperrt werden
- **Audit**: Vollständige Client-Historie

### 5. **Firewall-Integration**
```python
def _setup_firewall_rules(self):
    """Richtet Firewall-Regeln für VPN ein."""
    try:
        # Windows Firewall-Regeln
        if os.name == 'nt':
            firewall_rules = [
                f'netsh advfirewall firewall add rule name="NetzDefender VPN" dir=in action=allow protocol=UDP localport={self.server_port}',
                'netsh advfirewall firewall add rule name="NetzDefender VPN TUN" dir=in action=allow protocol=any interface="tun"',
                'netsh interface ipv4 set subinterface "tun" mtu=1500 store=persistent'
            ]
        else:
            # Linux iptables-Regeln
            firewall_rules = [
                f'iptables -A INPUT -p udp --dport {self.server_port} -j ACCEPT',
                'iptables -A FORWARD -i tun+ -j ACCEPT',
                'iptables -A FORWARD -o tun+ -j ACCEPT',
                f'iptables -t nat -A POSTROUTING -s {self.client_network} -j MASQUERADE'
            ]
        
        for rule in firewall_rules:
            try:
                subprocess.run(rule.split(), check=True, capture_output=True)
                print(f"[VPN-FIREWALL] Regel hinzugefügt: {rule}")
            except subprocess.CalledProcessError as e:
                print(f"[VPN-FIREWALL] Warnung bei Regel: {rule} - {e}")
                
    except Exception as e:
        print(f"[VPN-FIREWALL] Fehler bei Firewall-Setup: {e}")
```

**Was passiert hier:**
- Plattform-spezifische Firewall-Regeln werden erstellt
- VPN-Port wird geöffnet (Standard: 1194/UDP)
- NAT/Masquerading wird für Client-Traffic eingerichtet
- TUN-Interface wird konfiguriert

**Warum Firewall-Integration:**
- **Automatisierung**: Keine manuelle Firewall-Konfiguration
- **Sicherheit**: Nur notwendige Ports werden geöffnet
- **Plattform-Support**: Windows und Linux werden unterstützt
- **NAT**: Clients können auf Internet zugreifen

### 6. **Connection-Monitoring**
```python
def _monitor_connections(self):
    """Überwacht aktive VPN-Verbindungen."""
    while self.vpn_server_running:
        try:
            # OpenVPN Status-Datei lesen
            status_file = os.path.join(self.vpn_config_path, "openvpn-status.log")
            
            if os.path.exists(status_file):
                with open(status_file, 'r') as f:
                    status_content = f.read()
                
                # Aktive Verbindungen parsen
                current_connections = self._parse_status_file(status_content)
                
                # Verbindungsänderungen erkennen
                for client_name, connection_info in current_connections.items():
                    if client_name not in self.active_connections:
                        # Neue Verbindung
                        print(f"[VPN] Client verbunden: {client_name} ({connection_info['real_address']})")
                        self._log_connection_event(client_name, "connected", connection_info)
                    
                    self.active_connections[client_name] = connection_info
                
                # Getrennte Verbindungen erkennen
                disconnected = set(self.active_connections.keys()) - set(current_connections.keys())
                for client_name in disconnected:
                    print(f"[VPN] Client getrennt: {client_name}")
                    self._log_connection_event(client_name, "disconnected", self.active_connections[client_name])
                    del self.active_connections[client_name]
            
            time.sleep(30)  # Alle 30 Sekunden prüfen
            
        except Exception as e:
            print(f"[VPN-MONITOR] Fehler beim Monitoring: {e}")
            time.sleep(60)
```

**Was passiert hier:**
- OpenVPN Status-Datei wird kontinuierlich überwacht
- Neue und getrennte Verbindungen werden erkannt
- Connection-Events werden protokolliert
- Aktive Verbindungsliste wird aktualisiert

**Warum Connection-Monitoring:**
- **Sicherheit**: Überwachung wer wann verbunden ist
- **Troubleshooting**: Verbindungsprobleme erkennen
- **Audit**: Vollständige Verbindungshistorie
- **Kapazitätsplanung**: Anzahl gleichzeitiger Verbindungen

### 7. **VPN-Management API**
```python
class VPNManagementAPI:
    def __init__(self, vpn_manager):
        self.vpn = vpn_manager
    
    def create_client(self, client_data):
        """API-Endpoint für Client-Erstellung."""
        try:
            client_name = client_data.get('name')
            client_email = client_data.get('email')
            
            if not client_name:
                return {"error": "Client-Name erforderlich"}, 400
            
            result = self.vpn.create_client_config(client_name, client_email)
            
            if result['success']:
                return {
                    "success": True,
                    "client": result,
                    "message": "VPN-Client erfolgreich erstellt"
                }, 201
            else:
                return {"error": result['message']}, 500
                
        except Exception as e:
            return {"error": str(e)}, 500
    
    def get_status(self):
        """API-Endpoint für VPN-Status."""
        return {
            "success": True,
            "status": {
                "server_running": self.vpn.vpn_server_running,
                "active_connections": len(self.vpn.active_connections),
                "total_clients": len(self.vpn.client_configs),
                "server_port": self.vpn.server_port,
                "client_network": self.vpn.client_network
            }
        }, 200
```

**Was passiert hier:**
- REST API für VPN-Management wird bereitgestellt
- Client-Erstellung über API möglich
- Status-Abfragen für Monitoring
- Integration in Admin Dashboard

**Warum Management-API:**
- **Integration**: VPN in Admin Dashboard integrieren
- **Automatisierung**: Programmatische Client-Verwaltung
- **Skalierbarkeit**: Bulk-Operationen möglich
- **Remote-Management**: VPN von überall verwalten

## ❓ **Warum ist VPN-Integration so wichtig?**

### **Enterprise-Anforderungen:**
1. **Remote Work**: Mitarbeiter arbeiten von überall
2. **Sicherheit**: Verschlüsselter Zugang zum Firmennetzwerk
3. **Compliance**: Viele Branchen erfordern VPN
4. **Cost Efficiency**: Ein System statt mehrere Lösungen

### **Sicherheits-Benefits:**
1. **Verschlüsselung**: Alle Daten sind verschlüsselt
2. **Authentifizierung**: Nur autorisierte Benutzer
3. **Network Segmentation**: VPN-Clients in eigenem Netz
4. **Audit Trail**: Vollständige Verbindungshistorie

## 🔗 **Verbindungen zu anderen Dateien:**

### **Integration mit:**
- `admin_dashboard_api.py` → VPN-Status im Dashboard
- `enterprise_config.py` → VPN-Konfiguration
- `alert_system.py` → VPN-Verbindungs-Alerts
- Firewall-System → Automatische Regel-Erstellung

### **Datenfluss:**
1. **Admin** erstellt VPN-Client über Dashboard
2. **VPN Manager** generiert Zertifikate und Konfiguration
3. **Client** verbindet sich mit .ovpn Datei
4. **Monitoring** überwacht Verbindung
5. **Alerts** bei Verbindungsproblemen

## 📚 **Was kannst du hier lernen?**

### **Netzwerk-Sicherheit:**
1. **VPN-Technologie** - Wie VPNs funktionieren
2. **PKI (Public Key Infrastructure)** - Zertifikat-Management
3. **OpenVPN** - Industriestandard VPN-Software
4. **Firewall-Management** - Automatische Regel-Erstellung
5. **Network Routing** - Traffic-Routing und NAT

### **System-Administration:**
1. **Certificate Management** - SSL/TLS Zertifikate
2. **Process Management** - Externe Programme steuern
3. **File System Operations** - Konfigurationsdateien verwalten
4. **Cross-Platform Development** - Windows/Linux Support
5. **Service Monitoring** - Daemon-Überwachung

### **Enterprise-Integration:**
1. **API Design** - Management-Schnittstellen
2. **Configuration Management** - Flexible Konfiguration
3. **Logging & Auditing** - Compliance-konforme Protokollierung
4. **User Management** - Client-Lifecycle-Management
5. **Monitoring Integration** - Dashboard-Integration

## 🚀 **Praktische Übungen:**

### **Übung 1: Erweiterte Client-Verwaltung**
```python
def revoke_client_certificate(self, client_name):
    """Widerruft Client-Zertifikat."""
    try:
        cert_dir = os.path.join(self.vpn_config_path, "certs")
        crl_file = os.path.join(cert_dir, "crl.pem")
        
        # Certificate Revocation List (CRL) erstellen/updaten
        subprocess.run([
            "openssl", "ca", "-revoke", 
            os.path.join(self.vpn_config_path, "clients", client_name, f"{client_name}.crt"),
            "-keyfile", os.path.join(cert_dir, "ca.key"),
            "-cert", os.path.join(cert_dir, "ca.crt")
        ], check=True)
        
        # CRL neu generieren
        subprocess.run([
            "openssl", "ca", "-gencrl", "-out", crl_file,
            "-keyfile", os.path.join(cert_dir, "ca.key"),
            "-cert", os.path.join(cert_dir, "ca.crt")
        ], check=True)
        
        # Client-Status updaten
        if client_name in self.client_configs:
            self.client_configs[client_name]['status'] = 'revoked'
            self.client_configs[client_name]['revoked_at'] = datetime.now().isoformat()
        
        return {"success": True, "message": f"Client {client_name} widerrufen"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}
```

### **Übung 2: Bandwidth-Monitoring**
```python
def monitor_client_bandwidth(self):
    """Überwacht Bandbreiten-Nutzung der Clients."""
    try:
        # OpenVPN Status für Bandwidth-Daten parsen
        status_file = os.path.join(self.vpn_config_path, "openvpn-status.log")
        
        if not os.path.exists(status_file):
            return {}
        
        bandwidth_stats = {}
        
        with open(status_file, 'r') as f:
            lines = f.readlines()
        
        # Client-Statistiken parsen
        in_client_section = False
        for line in lines:
            if line.startswith("CLIENT_LIST"):
                in_client_section = True
                continue
            elif line.startswith("ROUTING_TABLE"):
                in_client_section = False
                continue
            
            if in_client_section and line.strip():
                parts = line.split(',')
                if len(parts) >= 6:
                    client_name = parts[0]
                    bytes_received = int(parts[4])
                    bytes_sent = int(parts[5])
                    
                    bandwidth_stats[client_name] = {
                        "bytes_received": bytes_received,
                        "bytes_sent": bytes_sent,
                        "total_bytes": bytes_received + bytes_sent,
                        "timestamp": datetime.now().isoformat()
                    }
        
        return bandwidth_stats
        
    except Exception as e:
        print(f"[VPN-BANDWIDTH] Fehler: {e}")
        return {}
```

### **Übung 3: VPN-Health-Check**
```python
def health_check(self):
    """Führt VPN-Gesundheitscheck durch."""
    health_status = {
        "overall_status": "healthy",
        "checks": {},
        "warnings": [],
        "errors": []
    }
    
    try:
        # 1. Server-Prozess prüfen
        if self.vpn_server_running:
            health_status["checks"]["server_process"] = "running"
        else:
            health_status["checks"]["server_process"] = "stopped"
            health_status["errors"].append("VPN-Server nicht gestartet")
        
        # 2. Zertifikate prüfen
        cert_dir = os.path.join(self.vpn_config_path, "certs")
        required_certs = ["ca.crt", "server.crt", "server.key", "dh.pem"]
        
        missing_certs = []
        for cert in required_certs:
            cert_path = os.path.join(cert_dir, cert)
            if not os.path.exists(cert_path):
                missing_certs.append(cert)
        
        if missing_certs:
            health_status["errors"].append(f"Fehlende Zertifikate: {', '.join(missing_certs)}")
            health_status["checks"]["certificates"] = "missing"
        else:
            health_status["checks"]["certificates"] = "present"
        
        # 3. Port-Verfügbarkeit prüfen
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(('', self.server_port))
            sock.close()
            health_status["checks"]["port_available"] = "available"
        except OSError:
            health_status["warnings"].append(f"Port {self.server_port} möglicherweise belegt")
            health_status["checks"]["port_available"] = "occupied"
        
        # 4. Firewall-Regeln prüfen (vereinfacht)
        health_status["checks"]["firewall"] = "assumed_configured"
        
        # 5. Gesamt-Status bestimmen
        if health_status["errors"]:
            health_status["overall_status"] = "unhealthy"
        elif health_status["warnings"]:
            health_status["overall_status"] = "warning"
        
        return health_status
        
    except Exception as e:
        health_status["overall_status"] = "error"
        health_status["errors"].append(f"Health-Check Fehler: {str(e)}")
        return health_status
```

## 🎯 **Zusammenfassung:**

`vpn_manager.py` ist das **Enterprise VPN-Herzstück**:
- **Vollständiger OpenVPN-Server** mit automatischer Konfiguration
- **PKI-Management** mit automatischer Zertifikat-Generierung
- **Client-Management** mit individuellen Konfigurationen
- **Firewall-Integration** für automatische Regel-Erstellung
- **Connection-Monitoring** für Sicherheit und Troubleshooting
- **Management-API** für Dashboard-Integration

Es ist ein perfektes Beispiel für:
- **Enterprise Network Security** - Professionelle VPN-Lösung
- **Automated PKI** - Selbstverwaltende Zertifikats-Infrastruktur
- **Cross-Platform Development** - Windows/Linux Support
- **System Integration** - Nahtlose Einbindung in Sicherheitssystem
- **API-First Design** - Alles über Schnittstellen steuerbar

**Das ist ein echtes Enterprise VPN-System!** 🌐
