-- 🛡️ NetzDefender AI - Admin Dashboard Datenbankschema
-- 🔒 Datenbankinitialisierung für das Admin-Dashboard

-- Tabelle für Server-Status
CREATE TABLE IF NOT EXISTS server_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    server_id TEXT NOT NULL,
    status TEXT NOT NULL,
    last_check TIMESTAMP,
    response_time FLOAT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabelle für Ereignisprotokolle
CREATE TABLE IF NOT EXISTS event_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    source TEXT,
    target TEXT,
    status TEXT,
    severity TEXT,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabelle für Benutzer (für zukünftige Erweiterungen)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE,
    role TEXT DEFAULT 'user',
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Tabelle für API-Schlüssel
CREATE TABLE IF NOT EXISTS api_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key_name TEXT NOT NULL,
    key_value TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    created_by INTEGER,
    FOREIGN KEY (created_by) REFERENCES users(id)
);

-- Tabelle für Netzwerkzonen
CREATE TABLE IF NOT EXISTS network_zones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    vlan_id INTEGER UNIQUE,
    ip_range TEXT NOT NULL,
    gateway TEXT,
    subnet_mask TEXT,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabelle für VLANs
CREATE TABLE IF NOT EXISTS vlans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vlan_id INTEGER UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    ip_range TEXT,
    gateway TEXT,
    subnet_mask TEXT,
    is_isolated BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabelle für Netzwerkgeräte
CREATE TABLE IF NOT EXISTS network_devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mac_address TEXT UNIQUE NOT NULL,
    ip_address TEXT,
    hostname TEXT,
    vlan_id INTEGER,
    zone_id INTEGER,
    device_type TEXT,
    is_managed BOOLEAN DEFAULT 0,
    last_seen TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vlan_id) REFERENCES vlans(id),
    FOREIGN KEY (zone_id) REFERENCES network_zones(id)
);

-- Tabelle für Firewall-Regeln
CREATE TABLE IF NOT EXISTS firewall_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    source_zone_id INTEGER,
    dest_zone_id INTEGER,
    protocol TEXT,
    port_range TEXT,
    action TEXT NOT NULL, -- ALLOW, DENY, LOG
    priority INTEGER DEFAULT 1000,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_zone_id) REFERENCES network_zones(id),
    FOREIGN KEY (dest_zone_id) REFERENCES network_zones(id)
);

-- Tabelle für NAC-Clienten (802.1X)
CREATE TABLE IF NOT EXISTS nac_clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mac_address TEXT UNIQUE NOT NULL,
    username TEXT,
    device_id TEXT,
    vlan_id INTEGER,
    auth_method TEXT DEFAULT '802.1X',
    auth_status TEXT DEFAULT 'PENDING',
    last_auth TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vlan_id) REFERENCES vlans(id)
);

-- Tabelle für ML-basierte Firewall-Entscheidungen
CREATE TABLE IF NOT EXISTS ml_firewall_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_ip TEXT NOT NULL,
    dest_ip TEXT NOT NULL,
    protocol TEXT,
    port INTEGER,
    decision TEXT NOT NULL, -- ALLOW, DENY, CHALLENGE
    confidence FLOAT,
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indizes für bessere Performance
CREATE INDEX IF NOT EXISTS idx_server_status_server_id ON server_status(server_id);
CREATE INDEX IF NOT EXISTS idx_event_logs_created_at ON event_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_event_logs_event_type ON event_logs(event_type);

-- Initiale Konfigurationseinträge
INSERT OR IGNORE INTO server_status (server_id, status, last_check) VALUES 
    ('live', 'unknown', NULL),
    ('training', 'unknown', NULL),
    ('test', 'unknown', NULL);
