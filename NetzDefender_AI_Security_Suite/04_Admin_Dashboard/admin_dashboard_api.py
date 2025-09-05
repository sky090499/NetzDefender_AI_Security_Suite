# 🛡️ NetzDefender AI - Admin Dashboard API
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 📊 Zentrales Dashboard für Multi-Server Überwachung

from flask import Flask, jsonify, request, render_template, current_app
from flask_cors import CORS
import json
import sqlite3
import requests
import threading
import time
from datetime import datetime, timedelta
import os
import psutil
import socket
import logging
import logging.handlers
from pathlib import Path

# Importiere die zentrale Konfiguration
from config import (
    DatabaseConfig, ServerConfig, SecurityConfig, 
    MonitoringConfig, LoggingConfig, SERVERS
)

# Importiere die Netzwerküberwachung
from network_monitor import network_monitor

class AdminDashboardAPI:
    def __init__(self):
        # Initialisiere Flask-App mit Konfiguration
        self.app = Flask(__name__, template_folder='templates')
        
        # Konfiguriere Flask-App
        self.app.config.update(
            SECRET_KEY=ServerConfig.SECRET_KEY,
            DATABASE=DatabaseConfig.PATH,
            DEBUG=ServerConfig.DEBUG
        )
        
        # Aktiviere CORS falls konfiguriert
        if SecurityConfig.ENABLE_CORS:
            CORS(self.app, resources={
                r"/api/*": {"origins": SecurityConfig.CORS_ORIGINS}
            })
        
        # Initialisiere Server-Status
        self.servers = SERVERS
        self._setup_logging()
        self._setup_database()
        self._register_routes()
        self._start_background_tasks()
    
    def _setup_logging(self):
        """Konfiguriert die Protokollierung"""
        # Erstelle Log-Verzeichnis falls nicht vorhanden
        log_dir = Path(LoggingConfig.LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Konfiguriere das Logging
        logging.basicConfig(
            level=getattr(logging, LoggingConfig.LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.handlers.RotatingFileHandler(
                    LoggingConfig.LOG_FILE,
                    maxBytes=LoggingConfig.MAX_BYTES,
                    backupCount=LoggingConfig.BACKUP_COUNT
                ),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('admin_dashboard')
        self.logger.info('Admin Dashboard wurde initialisiert')
    
    def _setup_database(self):
        """Initialisiert die Datenbank"""
        try:
            db_path = Path(DatabaseConfig.PATH)
            self.logger.info(f'Datenbankpfad: {db_path.absolute()}')
            
            # Erstelle das Verzeichnis, falls es nicht existiert
            db_path.parent.mkdir(parents=True, exist_ok=True)
            self.logger.info(f'Datenbankverzeichnis existiert: {db_path.parent.exists()}')
            
            # Stelle sicher, dass die Datenbank existiert
            with self.app.app_context():
                db = self.get_db()
                self.logger.info(f'Datenbankverbindung hergestellt: {db}')
                
                # Prüfe, ob die Tabelle bereits existiert
                cursor = db.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='network_zones'")
                table_exists = cursor.fetchone() is not None
                self.logger.info(f'Tabelle network_zones existiert bereits: {table_exists}')
                
                if not table_exists:
                    self.logger.info('Erstelle Datenbankschema...')
                    schema_path = Path(__file__).parent / 'schema.sql'
                    self.logger.info(f'Lade Schema von: {schema_path.absolute()}')
                    
                    with open(schema_path, 'r', encoding='utf-8') as f:
                        schema_sql = f.read()
                        self.logger.debug(f'Schema-SQL: {schema_sql[:200]}...')  # Log first 200 chars of schema
                        
                    cursor.executescript(schema_sql)
                    db.commit()
                    self.logger.info('Datenbankschema erfolgreich erstellt')
                else:
                    self.logger.info('Datenbankschema existiert bereits')
                
        except Exception as e:
            self.logger.error(f'Fehler bei der Datenbankinitialisierung: {str(e)}', exc_info=True)
            raise
    
    def get_db(self):
        """Holt eine Datenbankverbindung aus dem Pool"""
        if not hasattr(threading.current_thread(), '_database'):
            threading.current_thread()._database = sqlite3.connect(
                DatabaseConfig.PATH,
                timeout=DatabaseConfig.TIMEOUT,
                check_same_thread=False
            )
            threading.current_thread()._database.row_factory = sqlite3.Row
        return threading.current_thread()._database
    
    def close_db(self, exception=None):
        """Schließt die Datenbankverbindung"""
        db = getattr(threading.current_thread(), '_database', None)
        if db is not None:
            db.close()
    
    def _register_routes(self):
        """Registriert alle API-Routen"""
        # API-Endpunkte
        self.app.add_url_rule('/api/status', 'get_status', self.get_status, methods=['GET'])
        
        # Netzwerksegmentierung
        self.app.add_url_rule('/api/network/zones', 'manage_network_zones', 
                            self.manage_network_zones, methods=['GET', 'POST'])
        self.app.add_url_rule('/api/network/zones/<int:zone_id>', 'manage_network_zone', 
                            self.manage_network_zone, methods=['GET', 'PUT', 'DELETE'])
        self.app.add_url_rule('/api/servers', 'list_servers', self.list_servers, methods=['GET'])
        self.app.add_url_rule('/api/servers/<server_id>', 'get_server', self.get_server, methods=['GET'])
        self.app.add_url_rule('/api/events', 'get_events', self.get_events, methods=['GET'])
        
        # Netzwerk-API-Endpunkte
        self.app.add_url_rule('/api/network/interfaces', 'get_network_interfaces', 
                            self.get_network_interfaces, methods=['GET'])
        self.app.add_url_rule('/api/network/connections', 'get_network_connections', 
                            self.get_network_connections, methods=['GET'])
        self.app.add_url_rule('/api/network/bandwidth', 'get_bandwidth_usage', 
                            self.get_bandwidth_usage, methods=['GET'])
        self.app.add_url_rule('/api/network/stats', 'get_network_stats', 
                            self.get_network_stats, methods=['GET'])
        
        # Netzwerksegmentierung
        self.app.add_url_rule('/api/network/zones', 'manage_network_zones', self.manage_network_zones, methods=['GET', 'POST'])
        self.app.add_url_rule('/api/network/zones/<int:zone_id>', 'manage_network_zone', self.manage_network_zone, methods=['GET', 'PUT', 'DELETE'])
        
        # VLAN-Management
        self.app.add_url_rule('/api/network/vlans', 'manage_vlans', self.manage_vlans, methods=['GET', 'POST'])
        self.app.add_url_rule('/api/network/vlans/<int:vlan_id>', 'manage_vlan', self.manage_vlan, methods=['GET', 'PUT', 'DELETE'])
        
        # Firewall-Regeln
        self.app.add_url_rule('/api/network/firewall/rules', 'manage_firewall_rules', self.manage_firewall_rules, methods=['GET', 'POST'])
        self.app.add_url_rule('/api/network/firewall/rules/<int:rule_id>', 'manage_firewall_rule', self.manage_firewall_rule, methods=['GET', 'PUT', 'DELETE'])
        
        # NAC (Network Access Control)
        self.app.add_url_rule('/api/network/nac/devices', 'get_nac_devices', self.get_nac_devices, methods=['GET'])
        self.app.add_url_rule('/api/network/nac/devices/<mac_address>', 'manage_nac_device', self.manage_nac_device, methods=['GET', 'PUT'])
        
        # Web-Oberfläche
        self.app.add_url_rule('/', 'dashboard', self.dashboard)
        self.app.add_url_rule('/network', 'network_dashboard', self.network_dashboard)
        
        # Fehlerbehandlung
        self.app.register_error_handler(404, self.not_found_error)
        self.app.register_error_handler(500, self.internal_error)
        
        # Datenbankverbindung nach jeder Anfrage schließen
        self.app.teardown_appcontext(self.close_db)
    
    def _start_background_tasks(self):
        """Startet Hintergrundaufgaben"""
        self.logger.info("Hintergrundüberwachung gestartet")
        # Hier können zukünftige Hintergrundaufgaben gestartet werden
        
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Startet den Flask-Server"""
        self.logger.info(f"Starte Server auf {host}:{port} (Debug: {debug})")
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitor_servers)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        self.logger.info('Hintergrundüberwachung gestartet')
        self.app.run(host=host, port=port, debug=debug)
    
    def _monitor_servers(self):
        """Überwacht den Status aller Server im Hintergrund"""
        while self.monitoring_active:
            try:
                for server_id, server in self.servers.items():
                    self._check_server_status(server_id)
                time.sleep(MonitoringConfig.CHECK_INTERVAL)
            except Exception as e:
                self.logger.error(f'Fehler bei der Serverüberwachung: {str(e)}')
                time.sleep(60)  # Bei Fehlern 1 Minute warten
    
    def _check_server_status(self, server_id):
        """Überprüft den Status eines Servers"""
        server = self.servers.get(server_id)
        if not server:
            return
        
        start_time = time.time()
        status = 'offline'
        error_msg = None
        
        try:
            url = f"http://{server['host']}:{server['port']}/api/status"
            response = requests.get(
                url,
                headers={'X-API-Key': server['api_key']},
                timeout=MonitoringConfig.REQUEST_TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                status = 'online' if data.get('status') == 'ok' else 'error'
                if status == 'error':
                    error_msg = data.get('message', 'Unbekannter Fehler')
            else:
                status = 'error'
                error_msg = f'HTTP {response.status_code}'
                
        except requests.exceptions.RequestException as e:
            status = 'offline'
            error_msg = str(e)
        except Exception as e:
            status = 'error'
            error_msg = f'Interner Fehler: {str(e)}'
        
        # Server-Status aktualisieren
        response_time = (time.time() - start_time) * 1000  # in ms
        server['status'] = status
        server['last_check'] = datetime.now().isoformat()
        server['response_time'] = response_time
        
        # Ereignis protokollieren
        self._log_event(
            event_type='server_status',
            source=f"{server['host']}:{server['port']}",
            status=status,
            details=f"Antwortzeit: {response_time:.2f}ms" + (f" | Fehler: {error_msg}" if error_msg else ""),
            severity='high' if status != 'online' else 'info'
        )
        
        self.logger.info(f"Server {server['name']} ist {status} (Antwortzeit: {response_time:.2f}ms)")
    
    def _log_event(self, event_type, source=None, target=None, status=None, details=None, severity='info'):
        """Protokolliert ein Ereignis in der Datenbank"""
        try:
            db = self.get_db()
            cursor = db.cursor()
            cursor.execute(
                """
                INSERT INTO event_logs 
                (event_type, source, target, status, severity, details)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (event_type, source, target, status, severity, details)
            )
            db.commit()
            
            # Alte Einträge löschen, um die Datenbank klein zu halten
            cursor.execute(
                """
                DELETE FROM event_logs 
                WHERE id NOT IN (
                    SELECT id FROM event_logs 
                    ORDER BY created_at DESC 
                    LIMIT ?
                )
                """,
                (MonitoringConfig.MAX_LOG_ENTRIES,)
            )
            db.commit()
            
        except Exception as e:
            self.logger.error(f'Fehler beim Protokollieren des Ereignisses: {str(e)}')
    
    # API-Endpunkte
    def get_status(self):
        """Gibt den aktuellen Status des Dashboards zurück"""
        # Aktualisiere Netzwerkstatistiken
        network_stats = network_monitor.get_network_stats()
        
        return jsonify({
            'status': 'ok',
            'version': '1.0.0',
            'timestamp': datetime.now().isoformat(),
            'servers': len(self.servers),
            'network': {
                'interfaces_count': len(network_stats.get('interfaces', {})),
                'active_connections': len(network_stats.get('connections', [])),
                'last_updated': network_stats.get('last_update')
            }
        })
    
    def list_servers(self):
        """Listet alle konfigurierten Server auf"""
        return jsonify({
            'status': 'ok',
            'servers': [{
                'id': server_id,
                'name': server['name'],
                'host': server['host'],
                'port': server['port'],
                'status': server['status'],
                'last_check': server['last_check'],
                'response_time': server.get('response_time')
            } for server_id, server in self.servers.items()]
        })
    
    def get_server(self, server_id):
        """Gibt Details zu einem bestimmten Server zurück"""
        server = self.servers.get(server_id)
        if not server:
            return jsonify({'status': 'error', 'message': 'Server nicht gefunden'}), 404
            
        return jsonify({
            'status': 'ok',
            'server': {
                'id': server_id,
                'name': server['name'],
                'host': server['host'],
                'port': server['port'],
                'status': server['status'],
                'last_check': server['last_check'],
                'response_time': server.get('response_time')
            }
        })
    
    def get_events(self):
        """Gibt die letzten Ereignisse zurück"""
        limit = min(int(request.args.get('limit', 100)), 1000)
        event_type = request.args.get('type')
        
        try:
            db = self.get_db()
            query = "SELECT * FROM event_logs"
            params = []
            
            if event_type:
                query += " WHERE event_type = ?"
                params.append(event_type)
                
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            events = db.execute(query, params).fetchall()
            
            return jsonify({
                'status': 'ok',
                'count': len(events),
                'events': [dict(event) for event in events]
            })
            
        except Exception as e:
            self.logger.error(f'Fehler beim Abrufen der Ereignisse: {str(e)}')
            return jsonify({
                'status': 'error',
                'message': 'Interner Serverfehler beim Abrufen der Ereignisse'
            }), 500
    
    # Netzwerksegmentierung Methoden
    def manage_network_zones(self):
        """Verwaltet Netzwerkzonen (GET, POST)"""
        db = self.get_db()
        
        if request.method == 'GET':
            try:
                # Debug: Log database path and connection
                self.logger.info(f'Database path: {DatabaseConfig.PATH}')
                self.logger.info(f'Database connection: {db}')
                
                # Check if table exists
                cursor = db.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='network_zones'")
                table_exists = cursor.fetchone() is not None
                self.logger.info(f'Table network_zones exists: {table_exists}')
                
                if not table_exists:
                    self.logger.error('Table network_zones does not exist in the database')
                    return jsonify({'status': 'error', 'message': 'Network zones table not found'}), 500
                
                # Get all network zones with explicit column selection
                cursor.execute('''
                    SELECT id, name, description, vlan_id, ip_range, gateway, subnet_mask, is_active, 
                           created_at, updated_at 
                    FROM network_zones 
                    ORDER BY name
                ''')
                
                # Get column names from cursor description
                columns = [column[0] for column in cursor.description]
                zones = cursor.fetchall()
                
                # Log raw results
                self.logger.info(f'Found {len(zones)} network zones in database')
                
                # Convert to list of dicts
                zones_list = []
                for zone in zones:
                    zone_dict = dict(zip(columns, zone))
                    # Ensure all datetime objects are converted to strings
                    for key, value in zone_dict.items():
                        if hasattr(value, 'isoformat'):  # For datetime objects
                            zone_dict[key] = value.isoformat()
                    zones_list.append(zone_dict)
                
                self.logger.debug(f'Processed zones data: {zones_list}')
                return jsonify(zones_list), 200
                
            except Exception as e:
                self.logger.error(f'Error in manage_network_zones: {str(e)}', exc_info=True)
                return jsonify({'status': 'error', 'message': str(e)}), 500
            
        elif request.method == 'POST':
            # Neue Netzwerkzone erstellen
            data = request.get_json()
            required_fields = ['name', 'ip_range']
            
            if not all(field in data for field in required_fields):
                return jsonify({
                    'status': 'error',
                    'message': 'Erforderliche Felder fehlen: name, ip_range'
                }), 400
                
            try:
                cursor = db.execute(
                    'INSERT INTO network_zones (name, description, vlan_id, ip_range, gateway, subnet_mask) '
                    'VALUES (?, ?, ?, ?, ?, ?)',
                    (data['name'], data.get('description'), data.get('vlan_id'),
                     data['ip_range'], data.get('gateway'), data.get('subnet_mask'))
                )
                db.commit()
                
                zone_id = cursor.lastrowid
                self.logger.info(f'Neue Netzwerkzone erstellt: {data["name"]} (ID: {zone_id})')
                
                return jsonify({
                    'status': 'ok',
                    'message': 'Netzwerkzone erfolgreich erstellt',
                    'zone_id': zone_id
                }), 201
                
            except sqlite3.IntegrityError as e:
                db.rollback()
                return jsonify({
                    'status': 'error',
                    'message': 'Netzwerkzone existiert bereits',
                    'error': str(e)
                }), 409
                
    def manage_network_zone(self, zone_id):
        """Verwaltet eine einzelne Netzwerkzone (GET, PUT, DELETE)"""
        db = self.get_db()
        
        if request.method == 'GET':
            zone = db.execute('SELECT * FROM network_zones WHERE id = ?', (zone_id,)).fetchone()
            if zone:
                return jsonify(dict(zone)), 200
            return jsonify({'status': 'error', 'message': 'Netzwerkzone nicht gefunden'}), 404
            
        elif request.method == 'PUT':
            data = request.get_json()
            updates = []
            params = []
            
            for field in ['name', 'description', 'vlan_id', 'ip_range', 'gateway', 'subnet_mask', 'is_active']:
                if field in data:
                    updates.append(f"{field} = ?")
                    params.append(data[field])
                    
            if not updates:
                return jsonify({'status': 'error', 'message': 'Keine Aktualisierungen angegeben'}), 400
                
            params.append(zone_id)
            query = f"UPDATE network_zones SET {', '.join(updates)} WHERE id = ?"
            
            try:
                db.execute(query, params)
                db.commit()
                return jsonify({'status': 'ok', 'message': 'Netzwerkzone aktualisiert'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
                
        elif request.method == 'DELETE':
            try:
                db.execute('DELETE FROM network_zones WHERE id = ?', (zone_id,))
                db.commit()
                return jsonify({'status': 'ok', 'message': 'Netzwerkzone gelöscht'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
    
    # VLAN-Management Methoden
    def manage_vlans(self):
        """Verwaltet VLANs (GET, POST)"""
        db = self.get_db()
        
        if request.method == 'GET':
            vlans = db.execute('SELECT * FROM vlans ORDER BY vlan_id').fetchall()
            return jsonify([dict(vlan) for vlan in vlans]), 200
            
        elif request.method == 'POST':
            data = request.get_json()
            required_fields = ['vlan_id', 'name']
            
            if not all(field in data for field in required_fields):
                return jsonify({
                    'status': 'error',
                    'message': 'Erforderliche Felder fehlen: vlan_id, name'
                }), 400
                
            try:
                cursor = db.execute(
                    'INSERT INTO vlans (vlan_id, name, description, ip_range, gateway, subnet_mask, is_isolated) '
                    'VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (data['vlan_id'], data['name'], data.get('description'),
                     data.get('ip_range'), data.get('gateway'), data.get('subnet_mask'),
                     data.get('is_isolated', False))
                )
                db.commit()
                
                vlan_id = cursor.lastrowid
                self.logger.info(f'Neues VLAN erstellt: {data["name"]} (ID: {vlan_id})')
                
                return jsonify({
                    'status': 'ok',
                    'message': 'VLAN erfolgreich erstellt',
                    'vlan_id': vlan_id
                }), 201
                
            except sqlite3.IntegrityError as e:
                db.rollback()
                return jsonify({
                    'status': 'error',
                    'message': 'VLAN existiert bereits',
                    'error': str(e)
                }), 409
    
    def manage_vlan(self, vlan_id):
        """Verwaltet ein einzelnes VLAN (GET, PUT, DELETE)"""
        db = self.get_db()
        
        if request.method == 'GET':
            vlan = db.execute('SELECT * FROM vlans WHERE id = ?', (vlan_id,)).fetchone()
            if vlan:
                return jsonify(dict(vlan)), 200
            return jsonify({'status': 'error', 'message': 'VLAN nicht gefunden'}), 404
            
        elif request.method == 'PUT':
            data = request.get_json()
            updates = []
            params = []
            
            for field in ['name', 'description', 'ip_range', 'gateway', 'subnet_mask', 'is_isolated']:
                if field in data:
                    updates.append(f"{field} = ?")
                    params.append(data[field])
                    
            if not updates:
                return jsonify({'status': 'error', 'message': 'Keine Aktualisierungen angegeben'}), 400
                
            params.append(vlan_id)
            query = f"UPDATE vlans SET {', '.join(updates)} WHERE id = ?"
            
            try:
                db.execute(query, params)
                db.commit()
                return jsonify({'status': 'ok', 'message': 'VLAN aktualisiert'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
                
        elif request.method == 'DELETE':
            try:
                db.execute('DELETE FROM vlans WHERE id = ?', (vlan_id,))
                db.commit()
                return jsonify({'status': 'ok', 'message': 'VLAN gelöscht'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
    
    # Firewall-Regeln Methoden
    def manage_firewall_rules(self):
        """Verwaltet Firewall-Regeln (GET, POST)"""
        db = self.get_db()
        
        if request.method == 'GET':
            rules = db.execute('SELECT * FROM firewall_rules ORDER BY priority').fetchall()
            return jsonify([dict(rule) for rule in rules]), 200
            
        elif request.method == 'POST':
            data = request.get_json()
            required_fields = ['name', 'action', 'source_zone_id', 'dest_zone_id', 'protocol']
            
            if not all(field in data for field in required_fields):
                return jsonify({
                    'status': 'error',
                    'message': 'Erforderliche Felder fehlen: name, action, source_zone_id, dest_zone_id, protocol'
                }), 400
                
            try:
                cursor = db.execute(
                    'INSERT INTO firewall_rules (name, description, source_zone_id, dest_zone_id, '
                    'protocol, port_range, action, priority, is_active) '
                    'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (data['name'], data.get('description'), data['source_zone_id'],
                     data['dest_zone_id'], data['protocol'], data.get('port_range'),
                     data['action'], data.get('priority', 1000), data.get('is_active', True))
                )
                db.commit()
                
                rule_id = cursor.lastrowid
                self.logger.info(f'Neue Firewall-Regel erstellt: {data["name"]} (ID: {rule_id})')
                
                return jsonify({
                    'status': 'ok',
                    'message': 'Firewall-Regel erfolgreich erstellt',
                    'rule_id': rule_id
                }), 201
                
            except Exception as e:
                db.rollback()
                return jsonify({
                    'status': 'error',
                    'message': 'Fehler beim Erstellen der Firewall-Regel',
                    'error': str(e)
                }), 500
    
    def manage_firewall_rule(self, rule_id):
        """Verwaltet eine einzelne Firewall-Regel (GET, PUT, DELETE)"""
        db = self.get_db()
        
        if request.method == 'GET':
            rule = db.execute('SELECT * FROM firewall_rules WHERE id = ?', (rule_id,)).fetchone()
            if rule:
                return jsonify(dict(rule)), 200
            return jsonify({'status': 'error', 'message': 'Firewall-Regel nicht gefunden'}), 404
            
        elif request.method == 'PUT':
            data = request.get_json()
            updates = []
            params = []
            
            for field in ['name', 'description', 'source_zone_id', 'dest_zone_id', 
                         'protocol', 'port_range', 'action', 'priority', 'is_active']:
                if field in data:
                    updates.append(f"{field} = ?")
                    params.append(data[field])
                    
            if not updates:
                return jsonify({'status': 'error', 'message': 'Keine Aktualisierungen angegeben'}), 400
                
            params.append(rule_id)
            query = f"UPDATE firewall_rules SET {', '.join(updates)} WHERE id = ?"
            
            try:
                db.execute(query, params)
                db.commit()
                return jsonify({'status': 'ok', 'message': 'Firewall-Regel aktualisiert'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
                
        elif request.method == 'DELETE':
            try:
                db.execute('DELETE FROM firewall_rules WHERE id = ?', (rule_id,))
                db.commit()
                return jsonify({'status': 'ok', 'message': 'Firewall-Regel gelöscht'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
    
    # NAC (Network Access Control) Methoden
    def get_nac_devices(self):
        """Gibt alle NAC-Clienten zurück"""
        db = self.get_db()
        devices = db.execute('''
            SELECT n.*, v.name as vlan_name 
            FROM nac_clients n 
            LEFT JOIN vlans v ON n.vlan_id = v.id
            ORDER BY n.last_auth DESC
        ''').fetchall()
        
        return jsonify([dict(device) for device in devices]), 200
    
    def manage_nac_device(self, mac_address):
        """Verwaltet einen NAC-Clienten (GET, PUT)"""
        db = self.get_db()
        
        if request.method == 'GET':
            device = db.execute('''
                SELECT n.*, v.name as vlan_name 
                FROM nac_clients n 
                LEFT JOIN vlans v ON n.vlan_id = v.id
                WHERE n.mac_address = ?
            ''', (mac_address,)).fetchone()
            
            if device:
                return jsonify(dict(device)), 200
            return jsonify({'status': 'error', 'message': 'Gerät nicht gefunden'}), 404
            
        elif request.method == 'PUT':
            data = request.get_json()
            updates = []
            params = []
            
            for field in ['username', 'device_id', 'vlan_id', 'auth_method', 'auth_status']:
                if field in data:
                    updates.append(f"{field} = ?")
                    params.append(data[field])
                    
            if not updates:
                return jsonify({'status': 'error', 'message': 'Keine Aktualisierungen angegeben'}), 400
                
            # Aktualisiere das letzte Authentifizierungsdatum
            updates.append("last_auth = CURRENT_TIMESTAMP")
            
            params.append(mac_address)
            query = f"UPDATE nac_clients SET {', '.join(updates)} WHERE mac_address = ?"
            
            try:
                db.execute(query, params)
                db.commit()
                return jsonify({'status': 'ok', 'message': 'Gerätestatus aktualisiert'}), 200
            except Exception as e:
                db.rollback()
                return jsonify({'status': 'error', 'message': str(e)}), 500
    
    # Netzwerk-Dashboard Ansicht
    def network_dashboard(self):
        """Zeigt das Netzwerk-Dashboard an"""
        return render_template('network_dashboard.html')
        
    # Hilfsmethode zum Anwenden der Firewall-Regeln
    def _apply_firewall_rules(self, source_ip, dest_ip, protocol, port):
        """Wendet die Firewall-Regeln auf eine Netzwerkverbindung an"""
        db = self.get_db()
        
        # Hole die Zone der Quell- und Ziel-IP
        source_zone = db.execute('''
            SELECT id FROM network_zones 
            WHERE ? LIKE REPLACE(ip_range, '*', '%') 
            LIMIT 1
        ''', (source_ip,)).fetchone()
        
        dest_zone = db.execute('''
            SELECT id FROM network_zones 
            WHERE ? LIKE REPLACE(ip_range, '*', '%') 
            LIMIT 1
        ''', (dest_ip,)).fetchone()
        
        source_zone_id = source_zone['id'] if source_zone else None
        dest_zone_id = dest_zone['id'] if dest_zone else None
        
        # Finde die passende Firewall-Regel
        rule = db.execute('''
            SELECT * FROM firewall_rules 
            WHERE is_active = 1 
            AND (source_zone_id IS NULL OR source_zone_id = ?)
            AND (dest_zone_id IS NULL OR dest_zone_id = ?)
            AND (protocol IS NULL OR protocol = ?)
            AND (port_range IS NULL OR ? BETWEEN 
                 CAST(SUBSTR(port_range, 1, INSTR(port_range || '-', '-')-1) AS INTEGER) AND 
                 COALESCE(NULLIF(CAST(SUBSTR(port_range, INSTR(port_range, '-')+1) AS INTEGER), 0), 65535))
            ORDER BY priority
            LIMIT 1
        ''', (source_zone_id, dest_zone_id, protocol, port)).fetchone()
        
        # Standardmäßig verweigern, wenn keine Regel gefunden wurde
        if not rule:
            return False, 'Keine passende Regel gefunden - Standardmäßig verweigern'
            
        return rule['action'] == 'ALLOW', f"Regel: {rule['name']}"
    
    # Web-Oberfläche
    # Netzwerk-API-Endpunkte
    def get_network_interfaces(self):
        """Gibt Informationen über alle Netzwerkschnittstellen zurück"""
        stats = network_monitor.get_network_stats()
        return jsonify({
            'status': 'ok',
            'interfaces': stats.get('interfaces', {})
        })
    
    def get_network_connections(self):
        """Gibt aktive Netzwerkverbindungen zurück"""
        stats = network_monitor.get_network_stats()
        return jsonify({
            'status': 'ok',
            'connections': stats.get('connections', []),
            'count': len(stats.get('connections', []))
        })
    
    def get_bandwidth_usage(self):
        """Gibt die Bandbreitennutzung zurück"""
        stats = network_monitor.get_network_stats()
        return jsonify({
            'status': 'ok',
            'bandwidth': stats.get('bandwidth', {}),
            'last_updated': stats.get('last_update')
        })
    
    def get_network_stats(self):
        """Gibt alle Netzwerkstatistiken zurück"""
        stats = network_monitor.get_network_stats()
        return jsonify({
            'status': 'ok',
            'stats': stats
        })
    
    def dashboard(self):
        """Zeigt das Admin-Dashboard an"""
        # Hole Netzwerkstatistiken für das Dashboard
        network_stats = network_monitor.get_network_stats()
        
        return render_template('dashboard.html', 
                             servers=self.servers,
                             network_stats=network_stats)
    
    # Fehlerbehandlung
    def not_found_error(self, error):
        return jsonify({
            'status': 'error',
            'message': 'Ressource nicht gefunden',
            'path': request.path
        }), 404
    
    def internal_error(self, error):
        self.logger.error(f'Interner Serverfehler: {str(error)}')
        return jsonify({
            'status': 'error',
            'message': 'Ein interner Serverfehler ist aufgetreten',
            'error': str(error) if self.app.debug else None
        }), 500
    
    def __del__(self):
        """Bereinigt Ressourcen beim Beenden"""
        self.monitoring_active = False
        if hasattr(self, 'monitoring_thread') and self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        self.logger.info('Admin Dashboard wurde beendet')
        
        # Dashboard-Datenbank
        self.dashboard_db = "admin_dashboard.db"
        self._init_dashboard_database()
        
        # Monitoring-Thread
        self.monitoring_active = False
        self.monitoring_thread = None
        
        # Dashboard-Statistiken
        self.dashboard_stats = {
            "total_alerts": 0,
            "active_threats": 0,
            "servers_online": 0,
            "last_sync": None,
            "system_health": "unknown"
        }
        
        self.setup_routes()
        print("[ADMIN-DASHBOARD] Dashboard API initialisiert")
    
    def _init_dashboard_database(self):
        """Initialisiert Dashboard-Datenbank."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        # Tabelle für Server-Status
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS server_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                server_name TEXT,
                status TEXT,
                response_time REAL,
                cpu_usage REAL,
                memory_usage REAL,
                disk_usage REAL,
                timestamp TEXT
            )
        ''')
        
        # Tabelle für System-Events
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT,
                server_name TEXT,
                event_data TEXT,
                severity TEXT,
                timestamp TEXT,
                acknowledged BOOLEAN DEFAULT 0
            )
        ''')
        
        # Tabelle für Alerts
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT,
                title TEXT,
                message TEXT,
                severity TEXT,
                server_name TEXT,
                created_at TEXT,
                resolved_at TEXT,
                acknowledged BOOLEAN DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def setup_routes(self):
        """Konfiguriert Dashboard-Routen."""
        
        @self.app.route('/')
        def dashboard_home():
            """Hauptseite des Admin-Dashboards."""
            return render_template('admin_dashboard.html')
        
        @self.app.route('/api/dashboard/overview', methods=['GET'])
        def get_dashboard_overview():
            """Gibt Dashboard-Übersicht zurück."""
            try:
                overview = {
                    "servers": self._get_servers_status(),
                    "statistics": self._get_system_statistics(),
                    "recent_alerts": self._get_recent_alerts(limit=10),
                    "system_health": self._calculate_system_health(),
                    "last_updated": datetime.now().isoformat()
                }
                return jsonify(overview)
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/servers', methods=['GET'])
        def get_servers_status():
            """Gibt detaillierten Server-Status zurück."""
            try:
                servers_data = {}
                
                for server_id, server_config in self.servers.items():
                    server_data = self._get_detailed_server_status(server_id)
                    servers_data[server_id] = server_data
                
                return jsonify(servers_data)
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/alerts', methods=['GET'])
        def get_alerts():
            """Gibt aktuelle Alerts zurück."""
            try:
                limit = request.args.get('limit', 50, type=int)
                severity = request.args.get('severity', None)
                
                alerts = self._get_alerts(limit=limit, severity=severity)
                return jsonify({"alerts": alerts, "total": len(alerts)})
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/alerts/<int:alert_id>/acknowledge', methods=['POST'])
        def acknowledge_alert(alert_id):
            """Bestätigt einen Alert."""
            try:
                success = self._acknowledge_alert(alert_id)
                if success:
                    return jsonify({"success": True, "message": "Alert bestätigt"})
                else:
                    return jsonify({"error": "Alert nicht gefunden"}), 404
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/events', methods=['GET'])
        def get_system_events():
            """Gibt System-Events zurück."""
            try:
                limit = request.args.get('limit', 100, type=int)
                server = request.args.get('server', None)
                
                events = self._get_system_events(limit=limit, server=server)
                return jsonify({"events": events, "total": len(events)})
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/sync-status', methods=['GET'])
        def get_sync_status():
            """Gibt Model-Sync Status zurück."""
            try:
                sync_status = self._get_model_sync_status()
                return jsonify(sync_status)
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/performance', methods=['GET'])
        def get_performance_metrics():
            """Gibt Performance-Metriken zurück."""
            try:
                timeframe = request.args.get('timeframe', '24h')
                metrics = self._get_performance_metrics(timeframe)
                return jsonify(metrics)
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/server/<server_id>/restart', methods=['POST'])
        def restart_server(server_id):
            """Startet einen Server neu."""
            try:
                if server_id not in self.servers:
                    return jsonify({"error": "Server nicht gefunden"}), 404
                
                success = self._restart_server(server_id)
                if success:
                    self._log_event("server_restart", server_id, {"action": "restart"}, "info")
                    return jsonify({"success": True, "message": f"{self.servers[server_id]['name']} wird neugestartet"})
                else:
                    return jsonify({"error": "Neustart fehlgeschlagen"}), 500
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/dashboard/force-sync', methods=['POST'])
        def force_model_sync():
            """Erzwingt Model-Synchronisation."""
            try:
                success = self._force_model_sync()
                if success:
                    return jsonify({"success": True, "message": "Model-Sync gestartet"})
                else:
                    return jsonify({"error": "Sync konnte nicht gestartet werden"}), 500
            except Exception as e:
                return jsonify({"error": str(e)}), 500
    
    def _get_servers_status(self):
        """Holt aktuellen Status aller Server."""
        servers_status = {}
        
        for server_id, server_config in self.servers.items():
            try:
                # Ping Server
                start_time = time.time()
                response = requests.get(
                    f"http://{server_config['host']}:{server_config['port']}/api/health",
                    timeout=5
                )
                response_time = (time.time() - start_time) * 1000
                
                if response.status_code == 200:
                    server_data = response.json()
                    status = "online"
                else:
                    server_data = {}
                    status = "error"
                    
            except requests.RequestException:
                server_data = {}
                status = "offline"
                response_time = 0
            
            servers_status[server_id] = {
                "name": server_config["name"],
                "status": status,
                "response_time": response_time,
                "last_check": datetime.now().isoformat(),
                **server_data
            }
            
            # Update Server-Status in Config
            self.servers[server_id]["status"] = status
            self.servers[server_id]["last_check"] = datetime.now().isoformat()
        
        return servers_status
    
    def _get_detailed_server_status(self, server_id):
        """Holt detaillierten Status eines Servers."""
        server_config = self.servers[server_id]
        
        try:
            # Server-spezifische APIs aufrufen
            if server_id == "live":
                response = requests.get(
                    f"http://{server_config['host']}:{server_config['port']}/api/model/info",
                    timeout=5
                )
            elif server_id == "training":
                response = requests.get(
                    f"http://{server_config['host']}:{server_config['port']}/api/training/status",
                    timeout=5
                )
            else:
                response = requests.get(
                    f"http://{server_config['host']}:{server_config['port']}/api/status",
                    timeout=5
                )
            
            if response.status_code == 200:
                detailed_data = response.json()
            else:
                detailed_data = {"error": f"HTTP {response.status_code}"}
                
        except requests.RequestException as e:
            detailed_data = {"error": str(e)}
        
        # System-Metriken hinzufügen (falls lokal)
        if server_config["host"] in ["localhost", "127.0.0.1"]:
            detailed_data.update({
                "cpu_usage": psutil.cpu_percent(),
                "memory_usage": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent
            })
        
        return {
            "name": server_config["name"],
            "host": server_config["host"],
            "port": server_config["port"],
            "status": server_config["status"],
            "last_check": server_config["last_check"],
            "details": detailed_data
        }
    
    def _get_system_statistics(self):
        """Berechnet System-Statistiken."""
        # Zähle Online-Server
        online_servers = sum(1 for s in self.servers.values() if s["status"] == "online")
        
        # Hole Statistiken aus Datenbank
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        # Unbestätigte Alerts
        cursor.execute('SELECT COUNT(*) FROM alerts WHERE acknowledged = 0')
        unacknowledged_alerts = cursor.fetchone()[0]
        
        # Events der letzten 24h
        yesterday = (datetime.now() - timedelta(days=1)).isoformat()
        cursor.execute('SELECT COUNT(*) FROM system_events WHERE timestamp > ?', (yesterday,))
        recent_events = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "servers_online": online_servers,
            "total_servers": len(self.servers),
            "unacknowledged_alerts": unacknowledged_alerts,
            "recent_events": recent_events,
            "uptime": self._calculate_uptime(),
            "last_sync": self._get_last_sync_time()
        }
    
    def _get_recent_alerts(self, limit=10):
        """Holt aktuelle Alerts."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, alert_type, title, message, severity, server_name, created_at, acknowledged
            FROM alerts 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,))
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                "id": row[0],
                "type": row[1],
                "title": row[2],
                "message": row[3],
                "severity": row[4],
                "server": row[5],
                "created_at": row[6],
                "acknowledged": bool(row[7])
            })
        
        conn.close()
        return alerts
    
    def _calculate_system_health(self):
        """Berechnet Gesamt-Systemgesundheit."""
        online_servers = sum(1 for s in self.servers.values() if s["status"] == "online")
        total_servers = len(self.servers)
        
        if online_servers == total_servers:
            return "excellent"
        elif online_servers >= total_servers * 0.8:
            return "good"
        elif online_servers >= total_servers * 0.5:
            return "warning"
        else:
            return "critical"
    
    def _get_alerts(self, limit=50, severity=None):
        """Holt Alerts mit Filterung."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        if severity:
            cursor.execute('''
                SELECT id, alert_type, title, message, severity, server_name, created_at, acknowledged
                FROM alerts 
                WHERE severity = ?
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (severity, limit))
        else:
            cursor.execute('''
                SELECT id, alert_type, title, message, severity, server_name, created_at, acknowledged
                FROM alerts 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                "id": row[0],
                "type": row[1],
                "title": row[2],
                "message": row[3],
                "severity": row[4],
                "server": row[5],
                "created_at": row[6],
                "acknowledged": bool(row[7])
            })
        
        conn.close()
        return alerts
    
    def _acknowledge_alert(self, alert_id):
        """Bestätigt einen Alert."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE alerts SET acknowledged = 1 WHERE id = ?', (alert_id,))
        success = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return success
    
    def _get_system_events(self, limit=100, server=None):
        """Holt System-Events."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        if server:
            cursor.execute('''
                SELECT event_type, server_name, event_data, severity, timestamp
                FROM system_events 
                WHERE server_name = ?
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (server, limit))
        else:
            cursor.execute('''
                SELECT event_type, server_name, event_data, severity, timestamp
                FROM system_events 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
        
        events = []
        for row in cursor.fetchall():
            events.append({
                "type": row[0],
                "server": row[1],
                "data": json.loads(row[2]) if row[2] else {},
                "severity": row[3],
                "timestamp": row[4]
            })
        
        conn.close()
        return events
    
    def _get_model_sync_status(self):
        """Holt Model-Sync Status."""
        try:
            # Versuche Sync-Status von Sync-Manager zu holen
            # (In echter Implementierung würde hier API-Call stattfinden)
            return {
                "sync_active": True,
                "last_sync": "2025-01-01T14:30:00",
                "next_sync": "2025-01-01T14:45:00",
                "sync_interval": 15,
                "successful_syncs": 43,
                "failed_syncs": 2
            }
        except Exception:
            return {"error": "Sync-Status nicht verfügbar"}
    
    def _get_performance_metrics(self, timeframe):
        """Holt Performance-Metriken."""
        # Berechne Zeitraum
        if timeframe == "1h":
            start_time = datetime.now() - timedelta(hours=1)
        elif timeframe == "24h":
            start_time = datetime.now() - timedelta(days=1)
        elif timeframe == "7d":
            start_time = datetime.now() - timedelta(days=7)
        else:
            start_time = datetime.now() - timedelta(days=1)
        
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT server_name, AVG(cpu_usage), AVG(memory_usage), AVG(response_time)
            FROM server_status 
            WHERE timestamp > ?
            GROUP BY server_name
        ''', (start_time.isoformat(),))
        
        metrics = {}
        for row in cursor.fetchall():
            metrics[row[0]] = {
                "avg_cpu": row[1] or 0,
                "avg_memory": row[2] or 0,
                "avg_response_time": row[3] or 0
            }
        
        conn.close()
        return metrics
    
    def _restart_server(self, server_id):
        """Startet Server neu."""
        server_config = self.servers[server_id]
        
        try:
            response = requests.post(
                f"http://{server_config['host']}:{server_config['port']}/api/restart",
                headers={"Authorization": f"Bearer {server_config['api_key']}"},
                timeout=10
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
    
    def _force_model_sync(self):
        """Erzwingt Model-Synchronisation."""
        try:
            # Hier würde API-Call an Sync-Manager stattfinden
            return True
        except Exception:
            return False
    
    def _log_event(self, event_type, server_name, event_data, severity):
        """Loggt System-Event."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO system_events (event_type, server_name, event_data, severity, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            event_type,
            server_name,
            json.dumps(event_data),
            severity,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def _create_alert(self, alert_type, title, message, severity, server_name):
        """Erstellt neuen Alert."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (alert_type, title, message, severity, server_name, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            alert_type,
            title,
            message,
            severity,
            server_name,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def _calculate_uptime(self):
        """Berechnet System-Uptime."""
        # Vereinfacht für Demo
        return "15 days, 7:23:45"
    
    def _get_last_sync_time(self):
        """Holt letzte Sync-Zeit."""
        # Vereinfacht für Demo
        return "2025-01-01T14:30:00"
    
    def start_monitoring(self):
        """Startet kontinuierliches Monitoring."""
        if self.monitoring_active:
            return True, "Monitoring läuft bereits"
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        return True, "Dashboard-Monitoring gestartet"
    
    def _monitoring_loop(self):
        """Hauptschleife für kontinuierliches Monitoring."""
        while self.monitoring_active:
            try:
                # Server-Status prüfen
                servers_status = self._get_servers_status()
                
                # Alerts für offline Server erstellen
                for server_id, status in servers_status.items():
                    if status["status"] == "offline":
                        self._create_alert(
                            "server_offline",
                            f"{status['name']} offline",
                            f"Server {status['name']} ist nicht erreichbar",
                            "critical",
                            server_id
                        )
                
                # Server-Status in Datenbank speichern
                self._save_server_status(servers_status)
                
                time.sleep(60)  # Alle 60 Sekunden prüfen
                
            except Exception as e:
                print(f"[ADMIN-DASHBOARD] Monitoring-Fehler: {e}")
                time.sleep(120)
    
    def _save_server_status(self, servers_status):
        """Speichert Server-Status in Datenbank."""
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        for server_id, status in servers_status.items():
            cursor.execute('''
                INSERT INTO server_status 
                (server_name, status, response_time, cpu_usage, memory_usage, disk_usage, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                server_id,
                status["status"],
                status.get("response_time", 0),
                status.get("cpu_usage", 0),
                status.get("memory_usage", 0),
                status.get("disk_usage", 0),
                datetime.now().isoformat()
            ))
        
        conn.commit()
        conn.close()
    
    def start_dashboard(self):
        """Startet das Admin-Dashboard."""
        print("[ADMIN-DASHBOARD] Starte Admin-Dashboard...")
        
        # Starte Monitoring
        self.start_monitoring()
        
        # Starte Flask-App
        dashboard_host = self.config.get('dashboard_host', '0.0.0.0')
        dashboard_port = self.config.get('dashboard_port', 8080)
        
        print(f"[ADMIN-DASHBOARD] Dashboard verfuegbar unter http://{dashboard_host}:{dashboard_port}")
        
        self.app.run(
            host=dashboard_host,
            port=dashboard_port,
            debug=False,
            threaded=True
        )
    
    def stop_dashboard(self):
        """Stoppt das Dashboard."""
        self.monitoring_active = False
        return True, "Admin-Dashboard gestoppt"

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "live_server_host": "localhost",
        "live_server_port": 5001,
        "training_server_host": "localhost",
        "training_server_port": 5002,
        "test_server_host": "localhost",
        "test_server_port": 5003,
        "dashboard_host": "0.0.0.0",
        "dashboard_port": 8080
    }
    
    dashboard = AdminDashboardAPI(config)
    dashboard.start_dashboard()
