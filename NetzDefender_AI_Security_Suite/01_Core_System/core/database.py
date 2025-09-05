# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import sqlite3
import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from config.settings import CONFIG

class SecurityDatabase:
    """Zentrale Datenbank für Sicherheitsereignisse und Konfiguration."""
    
    def __init__(self):
        self.db_path = CONFIG["database_path"]
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialisiert die Datenbank-Tabellen."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Sicherheitsereignisse
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    event_type TEXT NOT NULL,
                    source_ip TEXT NOT NULL,
                    target_port INTEGER,
                    severity TEXT DEFAULT 'MEDIUM',
                    description TEXT,
                    raw_data TEXT,
                    blocked BOOLEAN DEFAULT FALSE,
                    resolved BOOLEAN DEFAULT FALSE
                )
            """)
            
            # Blacklist mit Ablaufzeiten
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS blacklist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ip_address TEXT UNIQUE NOT NULL,
                    added_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    expires_at DATETIME,
                    reason TEXT,
                    auto_added BOOLEAN DEFAULT TRUE,
                    block_count INTEGER DEFAULT 1
                )
            """)
            
            # Whitelist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS whitelist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ip_address TEXT UNIQUE NOT NULL,
                    added_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    description TEXT
                )
            """)
            
            # Netzwerk-Statistiken
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS network_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_connections INTEGER,
                    blocked_connections INTEGER,
                    unique_ips INTEGER,
                    top_attacking_ip TEXT,
                    system_load REAL,
                    memory_usage REAL
                )
            """)
            
            # ML-Modell Metriken
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ml_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    model_version TEXT,
                    accuracy REAL,
                    false_positive_rate REAL,
                    false_negative_rate REAL,
                    training_samples INTEGER
                )
            """)
            
            conn.commit()
    
    def log_security_event(self, event_type: str, source_ip: str, 
                          target_port: int = None, severity: str = "MEDIUM",
                          description: str = "", raw_data: dict = None) -> int:
        """Protokolliert ein Sicherheitsereignis."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO security_events 
                (event_type, source_ip, target_port, severity, description, raw_data)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (event_type, source_ip, target_port, severity, description, 
                  json.dumps(raw_data) if raw_data else None))
            
            event_id = cursor.lastrowid
            conn.commit()
            return event_id
    
    def add_to_blacklist(self, ip_address: str, reason: str = "", 
                        duration_hours: int = None) -> bool:
        """Fügt eine IP zur Blacklist hinzu."""
        if duration_hours is None:
            duration_hours = CONFIG["blacklist_duration_hours"]
        
        expires_at = datetime.now() + timedelta(hours=duration_hours)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO blacklist 
                    (ip_address, expires_at, reason, block_count)
                    VALUES (?, ?, ?, COALESCE(
                        (SELECT block_count + 1 FROM blacklist WHERE ip_address = ?), 1
                    ))
                """, (ip_address, expires_at, reason, ip_address))
                conn.commit()
                return True
            except sqlite3.Error:
                return False
    
    def is_blacklisted(self, ip_address: str) -> bool:
        """Prüft, ob eine IP auf der Blacklist steht."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) FROM blacklist 
                WHERE ip_address = ? AND (expires_at IS NULL OR expires_at > CURRENT_TIMESTAMP)
            """, (ip_address,))
            return cursor.fetchone()[0] > 0
    
    def is_whitelisted(self, ip_address: str) -> bool:
        """Prüft, ob eine IP auf der Whitelist steht."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) FROM whitelist WHERE ip_address = ?
            """, (ip_address,))
            return cursor.fetchone()[0] > 0
    
    def cleanup_expired_blacklist(self) -> int:
        """Entfernt abgelaufene Blacklist-Einträge."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM blacklist 
                WHERE expires_at IS NOT NULL AND expires_at <= CURRENT_TIMESTAMP
            """)
            removed_count = cursor.rowcount
            conn.commit()
            return removed_count
    
    def get_attack_statistics(self, hours: int = 24) -> Dict:
        """Holt Angriffs-Statistiken der letzten X Stunden."""
        since = datetime.now() - timedelta(hours=hours)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Gesamtanzahl Angriffe
            cursor.execute("""
                SELECT COUNT(*) FROM security_events 
                WHERE timestamp >= ?
            """, (since,))
            total_attacks = cursor.fetchone()[0]
            
            # Top Angreifer-IPs
            cursor.execute("""
                SELECT source_ip, COUNT(*) as attack_count 
                FROM security_events 
                WHERE timestamp >= ?
                GROUP BY source_ip 
                ORDER BY attack_count DESC 
                LIMIT 10
            """, (since,))
            top_attackers = cursor.fetchall()
            
            # Angriffstypen
            cursor.execute("""
                SELECT event_type, COUNT(*) as count 
                FROM security_events 
                WHERE timestamp >= ?
                GROUP BY event_type 
                ORDER BY count DESC
            """, (since,))
            attack_types = cursor.fetchall()
            
            return {
                "total_attacks": total_attacks,
                "top_attackers": top_attackers,
                "attack_types": attack_types,
                "period_hours": hours
            }
    
    def get_recent_events(self, limit: int = 100) -> List[Dict]:
        """Holt die neuesten Sicherheitsereignisse."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM security_events 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def backup_database(self, backup_path: str = None) -> str:
        """Erstellt ein Backup der Datenbank."""
        if backup_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{self.db_path}.backup_{timestamp}"
        
        with sqlite3.connect(self.db_path) as source:
            with sqlite3.connect(backup_path) as backup:
                source.backup(backup)
        
        return backup_path

# Globale Datenbankinstanz
db = SecurityDatabase()
