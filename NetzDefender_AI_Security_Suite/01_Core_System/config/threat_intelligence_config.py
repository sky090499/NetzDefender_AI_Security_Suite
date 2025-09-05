# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Konfiguration für Threat Intelligence System
"""

# Threat Intelligence Feed Konfiguration
THREAT_FEEDS_CONFIG = {
    'abuseipdb': {
        'enabled': False,  # Setze auf True, wenn API-Key verfügbar
        'api_key': '',     # API-Key von https://www.abuseipdb.com/
        'rate_limit': 1000,  # Anfragen pro Tag
        'timeout': 10,     # Timeout in Sekunden
        'cache_duration': 3600  # Cache-Dauer in Sekunden
    },
    
    'virustotal': {
        'enabled': False,  # Setze auf True, wenn API-Key verfügbar
        'api_key': '',     # API-Key von https://www.virustotal.com/
        'rate_limit': 500,   # Anfragen pro Tag
        'timeout': 15,     # Timeout in Sekunden
        'cache_duration': 7200  # Cache-Dauer in Sekunden
    },
    
    'alienvault': {
        'enabled': False,  # Setze auf True für kostenlose Nutzung
        'api_key': '',     # Optional: API-Key für erweiterte Features
        'rate_limit': 100,   # Anfragen pro Minute
        'timeout': 10,     # Timeout in Sekunden
        'cache_duration': 1800  # Cache-Dauer in Sekunden
    },
    
    'threatfox': {
        'enabled': False,  # Kostenloser Feed
        'api_key': '',     # Nicht erforderlich
        'rate_limit': 100,   # Anfragen pro Minute
        'timeout': 10,     # Timeout in Sekunden
        'cache_duration': 3600  # Cache-Dauer in Sekunden
    },
    
    'urlhaus': {
        'enabled': False,  # Kostenloser Feed
        'api_key': '',     # Nicht erforderlich
        'rate_limit': 100,   # Anfragen pro Minute
        'timeout': 10,     # Timeout in Sekunden
        'cache_duration': 3600  # Cache-Dauer in Sekunden
    }
}

# MITRE ATT&CK Konfiguration
MITRE_CONFIG = {
    'auto_update': True,           # Automatische Updates der MITRE-Daten
    'update_interval_hours': 24,   # Update-Intervall in Stunden
    'include_subtechniques': True, # Subtechniken einschließen
    'enterprise_only': False,      # Nur Enterprise-Techniken
    'mobile_only': False,          # Nur Mobile-Techniken
    'ics_only': False              # Nur ICS-Techniken
}

# Threat Intelligence Verarbeitung
INTELLIGENCE_CONFIG = {
    'auto_enrichment': True,       # Automatische Anreicherung von Erkennungen
    'confidence_threshold': 0.6,   # Mindest-Konfidenz für Threat Intelligence
    'max_cache_size': 10000,       # Maximale Cache-Größe
    'cache_cleanup_interval': 3600, # Cache-Bereinigung in Sekunden
    'enable_behavioral_analysis': True,  # Verhaltensanalyse aktivieren
    'enable_network_analysis': True,     # Netzwerkanalyse aktivieren
    'enable_file_analysis': False        # Dateianalyse aktivieren (erfordert zusätzliche Tools)
}

# Response-Automatisierung
RESPONSE_CONFIG = {
    'auto_block_high_confidence': True,  # Automatische Blockierung bei hoher Konfidenz
    'confidence_threshold_block': 0.8,   # Konfidenz-Schwellenwert für Blockierung
    'auto_quarantine': True,             # Automatische Quarantäne
    'quarantine_duration_hours': 24,     # Quarantäne-Dauer in Stunden
    'enable_playbooks': True,            # Response-Playbooks aktivieren
    'max_auto_responses': 10             # Maximale automatische Antworten pro Stunde
}

# Berichterstattung
REPORTING_CONFIG = {
    'enable_daily_reports': True,        # Tägliche Berichte
    'enable_weekly_reports': True,       # Wöchentliche Berichte
    'enable_monthly_reports': True,      # Monatliche Berichte
    'include_mitre_matrix': True,        # MITRE-Matrix in Berichten
    'include_threat_landscape': True,    # Bedrohungslage in Berichten
    'include_recommendations': True,     # Empfehlungen in Berichten
    'export_formats': ['json', 'csv', 'pdf'],  # Export-Formate
    'auto_export': True,                 # Automatischer Export
    'export_directory': 'exports/'       # Export-Verzeichnis
}

# Integration
INTEGRATION_CONFIG = {
    'enable_siem_integration': False,    # SIEM-Integration
    'enable_api_endpoints': True,        # API-Endpunkte
    'enable_webhooks': False,            # Webhook-Integration
    'enable_email_alerts': True,         # E-Mail-Benachrichtigungen
    'enable_slack_integration': False,   # Slack-Integration
    'enable_teams_integration': False,   # Teams-Integration
    'enable_jira_integration': False,    # Jira-Integration
    'enable_service_now_integration': False  # ServiceNow-Integration
}

# Performance-Optimierung
PERFORMANCE_CONFIG = {
    'max_concurrent_queries': 10,        # Maximale gleichzeitige Abfragen
    'query_timeout': 30,                 # Timeout für Abfragen in Sekunden
    'enable_connection_pooling': True,   # Verbindungspooling
    'max_connections': 20,               # Maximale Datenbankverbindungen
    'enable_query_caching': True,        # Abfrage-Caching
    'cache_ttl': 300,                    # Cache-TTL in Sekunden
    'enable_background_processing': True, # Hintergrundverarbeitung
    'max_background_jobs': 5             # Maximale Hintergrund-Jobs
}

# Sicherheit
SECURITY_CONFIG = {
    'enable_api_authentication': True,   # API-Authentifizierung
    'enable_rate_limiting': True,        # Rate-Limiting
    'max_api_requests_per_minute': 100,  # Maximale API-Anfragen pro Minute
    'enable_audit_logging': True,        # Audit-Logging
    'enable_encryption': True,           # Verschlüsselung
    'encryption_algorithm': 'AES-256',   # Verschlüsselungsalgorithmus
    'enable_ssl_verification': True,     # SSL-Verifizierung
    'allowed_ips': []                    # Erlaubte IP-Adressen (leer = alle)
}

# Standard-Konfiguration
DEFAULT_CONFIG = {
    'threat_feeds': THREAT_FEEDS_CONFIG,
    'mitre': MITRE_CONFIG,
    'intelligence': INTELLIGENCE_CONFIG,
    'response': RESPONSE_CONFIG,
    'reporting': REPORTING_CONFIG,
    'integration': INTEGRATION_CONFIG,
    'performance': PERFORMANCE_CONFIG,
    'security': SECURITY_CONFIG
}

def get_threat_intelligence_config() -> dict:
    """Gibt die Threat Intelligence Konfiguration zurück."""
    return DEFAULT_CONFIG.copy()

def update_threat_intelligence_config(new_config: dict):
    """Aktualisiert die Threat Intelligence Konfiguration."""
    global DEFAULT_CONFIG
    DEFAULT_CONFIG.update(new_config)

def validate_config(config: dict) -> tuple[bool, list[str]]:
    """Validiert die Konfiguration."""
    errors = []
    
    # Prüfe API-Keys
    for feed_name, feed_config in config.get('threat_feeds', {}).items():
        if feed_config.get('enabled', False):
            if feed_name in ['abuseipdb', 'virustotal'] and not feed_config.get('api_key'):
                errors.append(f"API-Key für {feed_name} fehlt")
    
    # Prüfe Schwellenwerte
    if config.get('intelligence', {}).get('confidence_threshold', 0) < 0 or \
       config.get('intelligence', {}).get('confidence_threshold', 0) > 1:
        errors.append("confidence_threshold muss zwischen 0 und 1 liegen")
    
    # Prüfe Timeouts
    for feed_name, feed_config in config.get('threat_feeds', {}).items():
        if feed_config.get('timeout', 0) <= 0:
            errors.append(f"timeout für {feed_name} muss größer als 0 sein")
    
    return len(errors) == 0, errors

def get_enabled_feeds(config: dict) -> list[str]:
    """Gibt eine Liste der aktivierten Threat Feeds zurück."""
    enabled_feeds = []
    
    for feed_name, feed_config in config.get('threat_feeds', {}).items():
        if feed_config.get('enabled', False):
            enabled_feeds.append(feed_name)
    
    return enabled_feeds

def get_feed_config(feed_name: str, config: dict = None) -> dict:
    """Gibt die Konfiguration für einen spezifischen Feed zurück."""
    if config is None:
        config = DEFAULT_CONFIG
    
    return config.get('threat_feeds', {}).get(feed_name, {})

def is_feed_enabled(feed_name: str, config: dict = None) -> bool:
    """Prüft, ob ein Feed aktiviert ist."""
    feed_config = get_feed_config(feed_name, config)
    return feed_config.get('enabled', False)

def get_api_key(feed_name: str, config: dict = None) -> str:
    """Gibt den API-Key für einen Feed zurück."""
    feed_config = get_feed_config(feed_name, config)
    return feed_config.get('api_key', '')

def get_rate_limit(feed_name: str, config: dict = None) -> int:
    """Gibt das Rate-Limit für einen Feed zurück."""
    feed_config = get_feed_config(feed_name, config)
    return feed_config.get('rate_limit', 100)

def get_timeout(feed_name: str, config: dict = None) -> int:
    """Gibt den Timeout für einen Feed zurück."""
    feed_config = get_feed_config(feed_name, config)
    return feed_config.get('timeout', 10)
