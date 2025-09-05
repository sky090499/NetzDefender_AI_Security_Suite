# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import os

CONFIG = {
    # === Betriebsmodi ===
    "simulation_mode": True,  # True = Testdaten, False = echte Netzwerkdaten
    "run_mode": "test",  # "test" oder "production"
    "debug_mode": True,  # Erweiterte Debug-Ausgaben
    
    # === Netzwerk-Monitoring ===
    "scan_interval_seconds": 5,  # Scan-Intervall
    "network_interface": "eth0",  # Netzwerk-Interface für Monitoring
    "monitor_ports": [22, 80, 443, 3389, 21, 25],  # Überwachte Ports
    "packet_capture_enabled": False,  # Paket-Erfassung (erfordert Root)
    
    # === Angriffserkennung ===
    "max_connections_per_ip": 50,  # Max. Verbindungen pro IP
    "suspicious_request_threshold": 100,  # Verdächtige Anfragen pro Minute
    "failed_login_threshold": 5,  # Fehlgeschlagene Login-Versuche
    "port_scan_detection": True,  # Port-Scan Erkennung
    "ddos_detection_enabled": True,  # DDoS-Erkennung
    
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
    "clustering_enabled": False,  # Multi-Server Clustering
    
    # === Monetarisierung ===
    "license_key": "",  # Lizenzschlüssel für kommerzielle Nutzung
    "usage_tracking": False,  # Nutzungsstatistiken
    "premium_features_enabled": False,  # Premium-Features
    
    # === Pfade ===
    "base_path": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data_path": "data",
    "models_path": "models",
    "logs_path": "logs",
    "config_path": "config",
}

# Dynamische Pfad-Konfiguration
for path_key in ["data_path", "models_path", "logs_path"]:
    CONFIG[path_key] = os.path.join(CONFIG["base_path"], CONFIG[path_key])
    os.makedirs(CONFIG[path_key], exist_ok=True)