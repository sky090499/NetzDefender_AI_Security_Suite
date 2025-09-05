# 🛡️ NetzDefender AI HOME Edition - Konfiguration
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 💰 Lizenz: HOME (29€/Jahr oder 99€ Einmalzahlung)

import os

# === LIZENZ-KONFIGURATION ===
LICENSE_CONFIG = {
    "edition": "HOME",
    "version": "2025.1.0",
    "license_type": "subscription",  # subscription oder perpetual
    "max_devices": 10,
    "max_users": 1,
    "features_enabled": {
        "basic_monitoring": True,
        "ai_detection": "basic",
        "real_time_alerts": True,
        "dashboard_app": True,
        "api_access": False,
        "multi_user": False,
        "compliance_reports": False,
        "premium_support": False,
        "custom_integration": False,
        "on_premise": False,
        "white_label": False
    }
}

CONFIG = {
    # === LIZENZ & EDITION ===
    "license_config": LICENSE_CONFIG,
    "license_key": "",  # Wird bei Aktivierung gesetzt
    "license_server": "https://license.netzdefender-ai.com",
    
    # === BETRIEBSMODI ===
    "simulation_mode": True,
    "run_mode": "home",  # home, business, enterprise
    "debug_mode": False,  # Reduziert für HOME
    
    # === NETZWERK-MONITORING (Begrenzt) ===
    "scan_interval_seconds": 30,  # Längere Intervalle für HOME
    "network_interface": "auto",
    "monitor_ports": [22, 80, 443, 3389],  # Basis-Ports
    "packet_capture_enabled": False,
    
    # === ANGRIFFSERKENNUNG (Basic) ===
    "max_connections_per_ip": 20,  # Niedrigere Limits
    "suspicious_request_threshold": 50,
    "failed_login_threshold": 3,
    "port_scan_detection": True,
    "ddos_detection_enabled": True,
    
    # === MACHINE LEARNING (Basic) ===
    "ml_enabled": True,
    "ml_model_path": "models/basic_detector.pkl",
    "ml_training_data_size": 1000,  # Kleinere Datensätze
    "ml_retrain_interval_hours": 72,  # Seltener
    
    # === BLACKLIST & WHITELIST ===
    "blacklist_enabled": True,
    "blacklist_duration_hours": 12,  # Kürzere Sperrzeit
    "whitelist_enabled": True,
    "allowed_ips": ["127.0.0.1"],
    "auto_unblock_enabled": True,
    
    # === LOGGING (Reduziert) ===
    "enable_logging": True,
    "log_path": "logs/security.log",
    "log_level": "INFO",
    "log_rotation_enabled": True,
    "max_log_size_mb": 50,  # Kleinere Logs
    "log_backup_count": 2,
    
    # === BENACHRICHTIGUNGEN ===
    "alert_on_attack": True,
    "email_alerts_enabled": False,  # Nur in höheren Editionen
    "webhook_alerts_enabled": False,
    
    # === API & WEB INTERFACE (Begrenzt) ===
    "api_enabled": False,  # Kein API-Zugriff in HOME
    "web_dashboard_enabled": True,
    "api_host": "127.0.0.1",  # Nur lokal
    "api_port": 5000,
    
    # === DATENBANK (SQLite) ===
    "database_enabled": True,
    "database_path": "data/security_home.db",
    "database_backup_enabled": False,  # Kein Auto-Backup
    
    # === PERFORMANCE (Begrenzt) ===
    "max_worker_threads": 2,  # Weniger Threads
    "memory_limit_mb": 256,   # Geringerer RAM-Verbrauch
    "cpu_usage_threshold": 50,
    "performance_monitoring": False,
    
    # === DEPLOYMENT ===
    "server_mode": False,
    "systemd_service": False,
    "docker_enabled": False,
    "clustering_enabled": False,
    
    # === HOME-SPEZIFISCHE FEATURES ===
    "parental_controls": True,
    "device_discovery": True,
    "simple_setup": True,
    "auto_updates": True,
    
    # === PFADE ===
    "base_path": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data_path": "data",
    "models_path": "models",
    "logs_path": "logs",
}

# Dynamische Pfad-Konfiguration
for path_key in ["data_path", "models_path", "logs_path"]:
    CONFIG[path_key] = os.path.join(CONFIG["base_path"], CONFIG[path_key])
    os.makedirs(CONFIG[path_key], exist_ok=True)

# Lizenz-Validierung
def validate_license():
    """Validiert die HOME-Lizenz."""
    if not CONFIG["license_key"]:
        return False, "Keine Lizenz aktiviert"
    
    # Hier würde echte Lizenz-Validierung stattfinden
    return True, "HOME Lizenz aktiv"

# Feature-Check
def is_feature_enabled(feature_name):
    """Prüft ob ein Feature in der HOME Edition verfügbar ist."""
    return LICENSE_CONFIG["features_enabled"].get(feature_name, False)
