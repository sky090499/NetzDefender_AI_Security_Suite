# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import os

# Standardkonfiguration
DEFAULT_CONFIG = {
    # === Betriebsmodi ===
    "mode": "test",  # "test" oder "live" - steuert ob Testdaten oder echte Netzwerküberwachung verwendet wird
    "debug_mode": False,  # Erweiterte Debug-Ausgaben (nur für Entwicklung)
    
    # === Netzwerk-Monitoring ===
    "scan_interval_seconds": 5,  # Scan-Intervall in Sekunden
    "network_interface": "auto",  # Automatische Erkennung oder spezifische Schnittstelle (z.B. "Ethernet", "Wi-Fi")
    "monitor_ports": [22, 80, 443, 3389, 21, 25, 53],  # Überwachte Ports
    "packet_capture_enabled": False,  # Paket-Erfassung (erfordert Admin-Rechte)
    
    # === Angriffserkennung ===
    "max_connections_per_ip": 30,  # Max. Verbindungen pro IP (Schutz vor DoS)
    "suspicious_request_threshold": 50,  # Verdächtige Anfragen pro Minute
    "failed_login_threshold": 3,  # Fehlgeschlagene Login-Versuche vor Sperre
    "port_scan_detection": True,  # Port-Scan Erkennung aktivieren
    "ddos_detection_enabled": True,  # DDoS-Erkennung aktivieren
    "enable_auto_block": True,  # Automatisches Blockieren von Angreifern
    
    # === Machine Learning ===
    "ml_enabled": True,  # ML-basierte Anomalieerkennung
    "ml_model_path": "models/anomaly_detector.pkl",
    "ml_training_data_size": 10000,  # Trainingsdaten-Größe
    "ml_retrain_interval_hours": 24,  # Modell-Neutraining
    
    # === Blacklist & Whitelist ===
    "blacklist_enabled": True,  # Automatisches Blacklisting
    "blacklist_duration_hours": 24,  # Blacklist-Dauer
    "whitelist_enabled": True,  # Whitelist-Schutz
    "allowed_ips": ["192.168.2.191", "127.0.0.1"],  # Vertrauenswürdige IPs
    "auto_unblock_enabled": True,  # Automatisches Entsperren
    
    # === Logging ===
    "enable_logging": True,
    "log_path": "logs/security.log",
    "log_level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "log_rotation_enabled": True,
    "max_log_size_mb": 100,
    "log_backup_count": 5,
    
    # === Benachrichtigungen ===
    "alert_on_attack": True,
    "email_alerts_enabled": False,  # E-Mail-Benachrichtigungen
    "email_smtp_server": "smtp.gmail.com",
    "email_smtp_port": 587,
    "email_username": "",  # Zu konfigurieren
    "email_password": "",  # Zu konfigurieren
    "email_recipients": [],  # E-Mail-Empfänger
    "webhook_alerts_enabled": False,  # Webhook-Benachrichtigungen
    "webhook_url": "",  # Webhook-URL
    
    # === API & Web Interface ===
    "api_enabled": True,
    "api_host": "0.0.0.0",
    "api_port": 5000,
    "api_auth_required": True,
    "api_token": "netzdefender_2025_secure_token",  # In Produktion ändern!
    "web_dashboard_enabled": True,
    
    # === Datenbank ===
    "database_enabled": True,
    "database_path": "data/security.db",
    "database_backup_enabled": True,
    "database_backup_interval_hours": 6,
    
    # === Performance ===
    "max_worker_threads": 4,
    "memory_limit_mb": 512,
    "cpu_usage_threshold": 80,
    "performance_monitoring": True,
    
    # === Server Deployment ===
    "server_mode": False,  # True für Rack-Server Deployment
    "systemd_service": True,  # Systemd Service erstellen
    "docker_enabled": False,  # Docker Container Support
    "cluster_mode": False,  # Multi-Server Cluster
    "load_balancer_enabled": False,  # Load Balancing
    
    # === Erweiterte Features ===
    "threat_intelligence_enabled": True,  # Threat Intelligence Integration
    "geo_blocking_enabled": False,  # Geografisches Blocking
    "rate_limiting_enabled": True,  # Globale Funktionen
}

def get_network_interfaces():
    """
    Ermittelt verfügbare Netzwerkschnittstellen.
    
    Returns:
        list: Liste der verfügbaren Netzwerkschnittstellen
    """
    if os.name == 'nt':  # Windows
        try:
            import wmi
            c = wmi.WMI()
            return [iface.Description for iface in c.Win32_NetworkAdapterConfiguration(IPEnabled=1) 
                   if iface.Description and 'Virtual' not in iface.Description]
        except ImportError:
            return []
    else:  # Linux/Mac
        try:
            import netifaces
            return netifaces.interfaces()
        except ImportError:
            return []

def is_valid_ip(ip):
    """
    Überprüft, ob eine IP-Adresse gültig ist.
    
    Args:
        ip (str): Die zu überprüfende IP-Adresse
        
    Returns:
        bool: True wenn die IP gültig ist, sonst False
    """
    import socket
    try:
        socket.inet_pton(socket.AF_INET, ip)
        return True
    except socket.error:
        try:
            socket.inet_pton(socket.AF_INET6, ip)
            return True
        except socket.error:
            return False

def get_default_interface():
    """
    Ermittelt die Standard-Netzwerkschnittstelle.
    
    Returns:
        str: Name der Standard-Netzwerkschnittstelle oder "Ethernet"
    """
    interfaces = get_network_interfaces()
    if not interfaces:
        return "Ethernet"
        
    # Bevorzuge kabelgebundene Verbindungen
    wired_keywords = ['eth', 'en', 'ethernet', 'lan', 'local area connection']
    for iface in interfaces:
        if any(keyword in iface.lower() for keyword in wired_keywords):
            return iface
    
    # Ansonsten nimm die erste verfügbare Schnittstelle
    return interfaces[0]

def load_config():
    """
    Lädt die Konfiguration mit folgenden Prioritäten:
    1. Werte aus Umgebungsvariablen (NETZ_DEFENDER_*)
    2. Werte aus der Standardkonfiguration
    
    Returns:
        dict: Die geladene Konfiguration
    """
    config = DEFAULT_CONFIG.copy()
    
    # Überschreibe mit Werten aus Umgebungsvariablen
    for key, default in DEFAULT_CONFIG.items():
        env_key = f"NETZ_DEFENDER_{key.upper()}"
        if env_key in os.environ:
            try:
                # Typkonvertierung basierend auf dem Standardwert
                if isinstance(default, bool):
                    config[key] = os.environ[env_key].lower() in ('true', '1', 't', 'yes', 'y')
                elif isinstance(default, int):
                    config[key] = int(os.environ[env_key])
                elif isinstance(default, float):
                    config[key] = float(os.environ[env_key])
                elif isinstance(default, list):
                    # Für Listen wie monitor_ports
                    if os.environ[env_key].startswith('[') and os.environ[env_key].endswith(']'):
                        # Als Python-Liste interpretieren
                        try:
                            import ast
                            config[key] = ast.literal_eval(os.environ[env_key])
                        except (ValueError, SyntaxError):
                            config[key] = [x.strip() for x in os.environ[env_key].strip('[]').split(',')]
                    else:
                        # Als kommaseparierte Liste interpretieren
                        config[key] = [x.strip() for x in os.environ[env_key].split(',')]
                else:
                    config[key] = os.environ[env_key]
            except (ValueError, TypeError) as e:
                print(f"[WARNUNG] Ungültiger Wert für {key}: {os.environ[env_key]}. Verwende Standardwert.")
    
    # Automatische Netzwerkschnittstellen-Erkennung
    if config["network_interface"].lower() == "auto":
        config["network_interface"] = get_default_interface()
    
    # Sicherstellen, dass kritische Pfade existieren
    os.makedirs(os.path.dirname(config["log_path"]), exist_ok=True)
    
    return config

# Globale Konfiguration initialisieren
CONFIG = load_config()
