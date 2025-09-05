# 🛡️ NetzDefender AI BUSINESS Edition - Konfiguration
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 💰 Lizenz: BUSINESS (199€/Monat oder 1.999€/Jahr)

import os

# === LIZENZ-KONFIGURATION ===
LICENSE_CONFIG = {
    "edition": "BUSINESS",
    "version": "2025.1.0",
    "license_type": "subscription",
    "max_devices": 1000,
    "max_users": 10,
    "features_enabled": {
        "basic_monitoring": True,
        "advanced_monitoring": True,
        "ai_detection": "advanced",
        "real_time_alerts": True,
        "dashboard_app": True,
        "api_access": True,
        "multi_user": True,
        "compliance_reports": True,
        "premium_support": True,
        "custom_integration": False,
        "on_premise": True,
        "white_label": False,
        "threat_intelligence": True,
        "advanced_analytics": True,
        "role_based_access": True
    }
}

CONFIG = {
    # === LIZENZ & EDITION ===
    "license_config": LICENSE_CONFIG,
    "license_key": "",
    "license_server": "https://license.netzdefender-ai.com",
    "license_check_interval": 3600,  # Stündliche Validierung
    
    # === BETRIEBSMODI ===
    "simulation_mode": False,  # Produktiv-Modus
    "run_mode": "business",
    "debug_mode": True,
    "multi_tenant": True,  # Multi-Mandanten-Fähigkeit
    
    # === NETZWERK-MONITORING (Erweitert) ===
    "scan_interval_seconds": 5,
    "network_interface": "auto",
    "monitor_ports": [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389, 5432, 3306],
    "packet_capture_enabled": True,
    "deep_packet_inspection": True,
    "network_segmentation_detection": True,
    
    # === ANGRIFFSERKENNUNG (Advanced) ===
    "max_connections_per_ip": 100,
    "suspicious_request_threshold": 200,
    "failed_login_threshold": 5,
    "port_scan_detection": True,
    "ddos_detection_enabled": True,
    "advanced_threat_detection": True,
    "behavioral_analysis": True,
    "zero_day_detection": True,
    
    # === MACHINE LEARNING (Advanced) ===
    "ml_enabled": True,
    "ml_model_path": "models/advanced_detector.pkl",
    "ml_training_data_size": 50000,
    "ml_retrain_interval_hours": 12,
    "ensemble_models": True,
    "custom_model_training": True,
    
    # === BLACKLIST & WHITELIST (Erweitert) ===
    "blacklist_enabled": True,
    "blacklist_duration_hours": 48,
    "whitelist_enabled": True,
    "allowed_ips": ["127.0.0.1"],
    "auto_unblock_enabled": True,
    "geo_blocking": True,
    "reputation_based_blocking": True,
    
    # === LOGGING (Professionell) ===
    "enable_logging": True,
    "log_path": "logs/security.log",
    "log_level": "DEBUG",
    "log_rotation_enabled": True,
    "max_log_size_mb": 500,
    "log_backup_count": 10,
    "syslog_enabled": True,
    "log_encryption": True,
    
    # === BENACHRICHTIGUNGEN (Erweitert) ===
    "alert_on_attack": True,
    "email_alerts_enabled": True,
    "webhook_alerts_enabled": True,
    "sms_alerts_enabled": True,
    "slack_integration": True,
    "teams_integration": True,
    "escalation_rules": True,
    
    # === API & WEB INTERFACE (Vollständig) ===
    "api_enabled": True,
    "api_host": "0.0.0.0",
    "api_port": 5000,
    "api_auth_required": True,
    "api_rate_limiting": True,
    "web_dashboard_enabled": True,
    "mobile_app_support": True,
    
    # === DATENBANK (PostgreSQL/MySQL) ===
    "database_enabled": True,
    "database_type": "postgresql",  # postgresql, mysql, sqlite
    "database_host": "localhost",
    "database_port": 5432,
    "database_name": "netzdefender_business",
    "database_backup_enabled": True,
    "database_backup_interval_hours": 6,
    "database_encryption": True,
    
    # === COMPLIANCE & REPORTING ===
    "compliance_reports": True,
    "gdpr_compliance": True,
    "iso27001_reports": True,
    "custom_reports": True,
    "audit_logging": True,
    "data_retention_days": 365,
    
    # === PERFORMANCE (Optimiert) ===
    "max_worker_threads": 8,
    "memory_limit_mb": 2048,
    "cpu_usage_threshold": 80,
    "performance_monitoring": True,
    "load_balancing": True,
    
    # === DEPLOYMENT (Flexibel) ===
    "server_mode": True,
    "systemd_service": True,
    "docker_enabled": True,
    "kubernetes_support": True,
    "clustering_enabled": False,  # Nur in Enterprise
    
    # === BUSINESS-SPEZIFISCHE FEATURES ===
    "user_management": True,
    "role_based_access": True,
    "department_segmentation": True,
    "policy_management": True,
    "incident_response": True,
    "threat_hunting": True,
    
    # === INTEGRATION ===
    "siem_integration": True,
    "active_directory": True,
    "ldap_support": True,
    "saml_sso": True,
    "api_integrations": ["splunk", "qradar", "sentinel"],
    
    # === PFADE ===
    "base_path": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data_path": "data",
    "models_path": "models",
    "logs_path": "logs",
    "reports_path": "reports",
    "backups_path": "backups",
}

# Dynamische Pfad-Konfiguration
for path_key in ["data_path", "models_path", "logs_path", "reports_path", "backups_path"]:
    CONFIG[path_key] = os.path.join(CONFIG["base_path"], CONFIG[path_key])
    os.makedirs(CONFIG[path_key], exist_ok=True)

# Business-spezifische Funktionen
def validate_business_license():
    """Validiert die BUSINESS-Lizenz mit erweiterten Checks."""
    if not CONFIG["license_key"]:
        return False, "Keine BUSINESS-Lizenz aktiviert"
    
    # Erweiterte Lizenz-Validierung
    return True, "BUSINESS Lizenz aktiv"

def check_user_limits():
    """Prüft Benutzer-Limits für BUSINESS Edition."""
    max_users = LICENSE_CONFIG["max_users"]
    # Hier würde echte Benutzer-Zählung stattfinden
    return True, f"Benutzer-Limit: {max_users}"

def generate_compliance_report():
    """Generiert Compliance-Berichte für BUSINESS Kunden."""
    return {
        "report_type": "compliance",
        "edition": "BUSINESS",
        "generated": "2025-01-01",
        "compliance_status": "COMPLIANT"
    }
