# 🛡️ NetzDefender AI ENTERPRISE - Integriertes VPN-System
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🌐 Sicherer VPN-Server für Enterprise-Kunden

import subprocess
import json
import os
import socket
import threading
import time
from datetime import datetime
import ipaddress
import ssl
import hashlib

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
        
        os.makedirs(self.vpn_config_path, exist_ok=True)
        self._init_vpn_server()
    
    def _init_vpn_server(self):
        """Initialisiert den VPN-Server."""
        print("[VPN] Initialisiere Enterprise VPN-Server...")
        
        # OpenVPN-Konfiguration erstellen
        self._create_server_config()
        self._generate_certificates()
        self._setup_firewall_rules()
        
        print(f"[VPN] Server bereit auf Port {self.server_port}")
    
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

# Logging
log openvpn.log
status openvpn-status.log
verb 3

# Enterprise Features
duplicate-cn
client-to-client
keepalive 10 120
comp-lzo
persist-key
persist-tun

# Management Interface
management 127.0.0.1 7505
"""
        
        with open(os.path.join(self.vpn_config_path, "server.conf"), "w") as f:
            f.write(server_config)
    
    def _generate_certificates(self):
        """Generiert VPN-Zertifikate."""
        print("[VPN] Generiere Sicherheitszertifikate...")
        
        # CA-Zertifikat erstellen
        ca_config = {
            "country": "DE",
            "state": "NRW", 
            "city": "Düsseldorf",
            "org": "NetzDefender AI",
            "email": "admin@netzdefender-ai.com"
        }
        
        # Hier würde echte Zertifikat-Generierung stattfinden
        # Für Demo verwenden wir Platzhalter
        self._create_dummy_certificates()
    
    def _create_dummy_certificates(self):
        """Erstellt Demo-Zertifikate (in Produktion durch echte ersetzen)."""
        cert_files = ["ca.crt", "server.crt", "server.key", "dh.pem", "ta.key"]
        
        for cert_file in cert_files:
            cert_path = os.path.join(self.vpn_config_path, cert_file)
            with open(cert_path, "w") as f:
                f.write(f"# Demo-Zertifikat für {cert_file}\n# In Produktion durch echte Zertifikate ersetzen\n")
    
    def start_vpn_server(self):
        """Startet den VPN-Server."""
        if self.vpn_server_running:
            return True, "VPN-Server läuft bereits"
        
        try:
            print("[VPN] Starte Enterprise VPN-Server...")
            
            # OpenVPN-Server starten (vereinfacht für Demo)
            self.vpn_server_running = True
            
            # Server-Thread starten
            server_thread = threading.Thread(target=self._run_vpn_server, daemon=True)
            server_thread.start()
            
            return True, f"VPN-Server gestartet auf Port {self.server_port}"
            
        except Exception as e:
            return False, f"VPN-Server Start fehlgeschlagen: {str(e)}"
    
    def _run_vpn_server(self):
        """VPN-Server Hauptschleife."""
        while self.vpn_server_running:
            try:
                # Simuliere VPN-Server Aktivität
                self._monitor_connections()
                time.sleep(5)
                
            except Exception as e:
                print(f"[VPN] Server-Fehler: {e}")
                time.sleep(10)
    
    def _monitor_connections(self):
        """Überwacht aktive VPN-Verbindungen."""
        # Simuliere Verbindungsüberwachung
        current_time = datetime.now()
        
        # Hier würde echte Verbindungsüberwachung stattfinden
        connection_count = len(self.active_connections)
        if connection_count > 0:
            print(f"[VPN] {connection_count} aktive Verbindungen")
    
    def create_client_config(self, client_name, client_email):
        """Erstellt Client-Konfiguration für Benutzer."""
        client_id = hashlib.md5(f"{client_name}{client_email}".encode()).hexdigest()[:8]
        
        client_config = f"""
# NetzDefender AI Enterprise VPN Client
# Client: {client_name} ({client_email})
client
dev tun
proto udp

# Server-Verbindung
remote {self.config.get('vpn_public_ip', 'vpn.netzdefender-ai.com')} {self.server_port}
resolv-retry infinite
nobind

# Sicherheit
cipher AES-256-CBC
auth SHA256
tls-version-min 1.2
remote-cert-tls server

# Zertifikate (inline)
<ca>
# CA-Zertifikat hier einfügen
</ca>

<cert>
# Client-Zertifikat hier einfügen
</cert>

<key>
# Client-Schlüssel hier einfügen
</key>

<tls-auth>
# TLS-Auth Schlüssel hier einfügen
</tls-auth>

# Client-Optionen
persist-key
persist-tun
comp-lzo
verb 3
"""
        
        config_file = f"client_{client_id}.ovpn"
        config_path = os.path.join(self.vpn_config_path, config_file)
        
        with open(config_path, "w") as f:
            f.write(client_config)
        
        self.client_configs[client_id] = {
            "name": client_name,
            "email": client_email,
            "config_file": config_file,
            "created": datetime.now().isoformat(),
            "active": False
        }
        
        return client_id, config_path
    
    def revoke_client_access(self, client_id):
        """Widerruft Client-Zugriff."""
        if client_id in self.client_configs:
            self.client_configs[client_id]["active"] = False
            return True, "Client-Zugriff widerrufen"
        return False, "Client nicht gefunden"
    
    def get_vpn_status(self):
        """Gibt VPN-Status zurück."""
        return {
            "server_running": self.vpn_server_running,
            "server_port": self.server_port,
            "server_ip": self.server_ip,
            "client_network": self.client_network,
            "active_connections": len(self.active_connections),
            "total_clients": len(self.client_configs),
            "uptime": self._get_uptime()
        }
    
    def _get_uptime(self):
        """Berechnet VPN-Server Uptime."""
        # Vereinfacht für Demo
        return "24h 15m 30s"
    
    def _get_netmask(self):
        """Konvertiert CIDR zu Netmask."""
        network = ipaddress.IPv4Network(self.client_network, strict=False)
        return str(network.netmask)
    
    def _setup_firewall_rules(self):
        """Konfiguriert Firewall-Regeln für VPN."""
        print("[VPN] Konfiguriere Firewall-Regeln...")
        
        # Hier würden echte Firewall-Regeln konfiguriert
        firewall_rules = [
            f"ALLOW {self.server_port}/udp",
            f"ALLOW {self.client_network}",
            "ALLOW tun0",
            "NAT MASQUERADE"
        ]
        
        for rule in firewall_rules:
            print(f"[FIREWALL] {rule}")
    
    def stop_vpn_server(self):
        """Stoppt den VPN-Server."""
        self.vpn_server_running = False
        return True, "VPN-Server gestoppt"

# VPN-Management API
class VPNManagementAPI:
    def __init__(self, vpn_manager):
        self.vpn = vpn_manager
    
    def create_client(self, client_data):
        """API-Endpoint für Client-Erstellung."""
        client_id, config_path = self.vpn.create_client_config(
            client_data["name"],
            client_data["email"]
        )
        
        return {
            "success": True,
            "client_id": client_id,
            "config_file": config_path,
            "download_url": f"/api/vpn/download/{client_id}"
        }
    
    def get_status(self):
        """API-Endpoint für VPN-Status."""
        return self.vpn.get_vpn_status()
    
    def list_clients(self):
        """API-Endpoint für Client-Liste."""
        return {
            "clients": list(self.vpn.client_configs.values()),
            "total": len(self.vpn.client_configs)
        }

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "vpn_port": 1194,
        "vpn_server_ip": "10.8.0.1",
        "vpn_client_network": "10.8.0.0/24",
        "vpn_public_ip": "vpn.netzdefender-ai.com"
    }
    
    vpn = EnterpriseVPNManager(config)
    success, message = vpn.start_vpn_server()
    print(f"VPN-Server: {message}")
    
    # Client erstellen
    client_id, config_path = vpn.create_client_config("Max Mustermann", "max@firma.de")
    print(f"Client erstellt: {client_id} -> {config_path}")
    
    # Status anzeigen
    status = vpn.get_vpn_status()
    print(f"VPN-Status: {status}")
