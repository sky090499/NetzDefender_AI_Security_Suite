"""
Configuration settings for the NetzDefender Demo application.
This module contains all configuration parameters and settings.
"""
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).parent.absolute()

# Logging configuration
LOG_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '''
                asctime: %(asctime)s
                name: %(name)s
                levelname: %(levelname)s
                message: %(message)s
                pathname: %(pathname)s
                funcName: %(funcName)s
                lineno: %(lineno)d
            '''.replace('\n', ' ').strip(),
            'datefmt': '%Y-%m-%d %H:%M:%S'
        }
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'level': 'DEBUG',
            'formatter': 'json',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'netzdefender_demo.log'),
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 5,
            'encoding': 'utf-8'
        }
    },
    'loggers': {
        '': {  # root logger
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True
        },
        'werkzeug': {
            'handlers': ['console', 'file'],
            'level': 'WARNING',
            'propagate': False
        }
    }
}

# Flask application configuration
class Config:
    """Base configuration class."""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-please-change-in-production'
    
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f'sqlite:///{os.path.join(BASE_DIR, "netzdefender_demo.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Rate limiting
    RATELIMIT_DEFAULT = '200 per day;50 per hour'
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')
    
    # API settings
    API_PREFIX = '/api/v1'
    
    # Demo mode settings
    DEMO_MODE = os.environ.get('DEMO_MODE', 'true').lower() == 'true'
    DEMO_USER = 'demo@example.com'
    DEMO_PASSWORD = 'demo123'  # In production, use environment variables
    
    # Attack simulation settings
    SIMULATION_INTERVAL = int(os.environ.get('SIMULATION_INTERVAL', '60'))  # seconds
    MAX_ATTEMPTS = int(os.environ.get('MAX_ATTEMPTS', '1000'))
    
    # Logging configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    @staticmethod
    def init_app(app):
        """Initialize Flask application with this configuration."""
        pass


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False
    SECRET_KEY = 'dev-key-please-change-in-production'
    
    # Enable more verbose logging in development
    LOG_LEVEL = 'DEBUG'
    
    # Disable SSL for development
    SESSION_COOKIE_SECURE = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DEBUG = False
    
    # Use in-memory SQLite for tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # Disable CSRF protection in testing
    WTF_CSRF_ENABLED = False
    
    # Faster password hashing for tests
    BCRYPT_LOG_ROUNDS = 4


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False
    
    # Production security settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Use environment variable for secret key in production
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    if not SECRET_KEY:
        raise ValueError('SECRET_KEY environment variable must be set in production')
    
    # Production logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'WARNING')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config(config_name: Optional[str] = None) -> Config:
    """
    Get the appropriate configuration class based on the environment.
    
    Args:
        config_name: Name of the configuration to use ('development', 'testing', 'production')
        
    Returns:
        Config: The configuration class
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    return config.get(config_name, config['default'])


# Attack patterns configuration
ATTACK_PATTERNS = {
    'SQL_INJECTION': {
        'name': 'SQL Injection',
        'description': 'Attempts to inject SQL commands into queries',
        'severity': 0.9,
        'patterns': [
            (r"([';]+\s*(?:--|#|%23|/\*)|(?:union|select|insert|delete|drop|update|exec|xp_cmdshell)\s+[a-z])", 0.95),
            (r"([';]+\s*(?:or|and)\s+['\d\s=]|1=1|1=0)", 0.8),
            (r"(?:select\s+.*?\s+from\s+\w+\s+where\s+[^;]+;?\s*$)", 0.85)
        ]
    },
    'XSS': {
        'name': 'Cross-Site Scripting',
        'description': 'Attempts to inject client-side scripts',
        'severity': 0.8,
        'patterns': [
            (r"<script\b[^>]*>([\s\S]*?)</script>", 0.95),
            (r"(on\w+\s*=|javascript:)", 0.85),
            (r"<[\s\S]*?\s(?:src|href|data)\s*=\s*[\"']?javascript:", 0.9)
        ]
    },
    'PATH_TRAVERSAL': {
        'name': 'Path Traversal',
        'description': 'Attempts to access files outside web root',
        'severity': 0.85,
        'patterns': [
            (r"(?:\.\./|\.\\){2,}", 0.9),
            (r"/(?:(?:etc|var|usr|home|windows|winnt|system32)/[\w.\-~]*)+", 0.85),
            (r"(?:/|\\)(?:etc/passwd|boot\.ini|win\.ini|autoexec\.bat)", 0.95)
        ]
    },
    'COMMAND_INJECTION': {
        'name': 'Command Injection',
        'description': 'Attempts to execute system commands',
        'severity': 0.95,
        'patterns': [
            (r"[;&|]\s*(?:ls|dir|cat|rm|del|wget|curl|bash|sh|python|perl|ruby|php)\b", 0.95),
            (r"`[^`]+`|\$\([^)]+\)", 0.9),
            (r"(?:\|\s*\w+\s*=|\|\s*\w+\s*;|\|\s*\w+\s*$)", 0.85)
        ]
    }
}

# Default simulation parameters
DEFAULT_SIMULATION_PARAMS = {
    'attack_interval': 30,  # seconds between attacks
    'min_attack_duration': 5,  # minimum seconds to run attack simulation
    'max_attack_duration': 300,  # maximum seconds to run attack simulation
    'attack_types': list(ATTACK_PATTERNS.keys()),
    'success_rate': 0.7,  # 70% of simulated attacks should be successful
    'max_concurrent_attacks': 5
}

# Rate limiting configuration
RATE_LIMITS = {
    'default': '200 per day;50 per hour',
    'auth': '10 per minute',
    'api': '1000 per hour',
    'attack_simulation': '10 per minute'
}

# API versioning
API_VERSIONS = {
    'v1': {
        'version': '1.0',
        'status': 'active',
        'deprecated': False,
        'endpoints': [
            '/api/v1/attacks',
            '/api/v1/stats',
            '/api/v1/simulate',
            '/api/v1/logs'
        ]
    }
}

# Feature flags
FEATURE_FLAGS = {
    'enable_attack_simulation': True,
    'enable_real_time_monitoring': True,
    'enable_api_documentation': True,
    'enable_admin_interface': False,
    'enable_attack_visualization': True
}

# Alert thresholds
ALERT_THRESHOLDS = {
    'high_severity': 0.8,
    'medium_severity': 0.5,
    'low_severity': 0.2,
    'max_alerts_per_minute': 10,
    'alert_cooldown': 300  # seconds
}

# Email notification settings
EMAIL_CONFIG = {
    'enabled': False,  # Set to True to enable email notifications
    'server': os.environ.get('SMTP_SERVER', 'smtp.example.com'),
    'port': int(os.environ.get('SMTP_PORT', 587)),
    'use_tls': os.environ.get('SMTP_USE_TLS', 'true').lower() == 'true',
    'username': os.environ.get('SMTP_USERNAME', ''),
    'password': os.environ.get('SMTP_PASSWORD', ''),
    'default_sender': os.environ.get('DEFAULT_EMAIL_SENDER', 'noreply@example.com'),
    'admin_email': os.environ.get('ADMIN_EMAIL', 'admin@example.com')
}

# Scheduled tasks
SCHEDULED_TASKS = [
    {
        'id': 'cleanup_old_logs',
        'func': 'netzdefender_demo.tasks.cleanup_old_logs',
        'trigger': 'interval',
        'hours': 24,
        'args': (30,)  # Keep logs for 30 days
    },
    {
        'id': 'generate_daily_report',
        'func': 'netzdefender_demo.tasks.generate_daily_report',
        'trigger': 'cron',
        'hour': 0,  # Run at midnight
        'minute': 0
    }
]
