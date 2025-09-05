from flask import Flask, render_template_string, jsonify, request, send_file
import os
import sys
import socket
import platform
import psutil
import subprocess
import random
import json
import csv
import io
from datetime import datetime, timedelta

# Demo-Daten für das Dashboard
def generate_demo_events(count=50):
    event_types = ['Port-Scan', 'Brute-Force', 'DDoS', 'Malware', 'Anomalie', 'Login-Versuch']
    statuses = ['Blockiert', 'Erfolgreich', 'Fehlgeschlagen', 'Überwacht']
    severities = ['Niedrig', 'Mittel', 'Hoch', 'Kritisch']
    sources = [f'192.168.1.{random.randint(1, 255)}' for _ in range(10)]
    targets = [f'192.168.1.{random.randint(1, 255)}' for _ in range(10)]
    
    events = []
    for i in range(count):
        event_time = (datetime.now() - timedelta(minutes=random.randint(0, 1440))).strftime('%d.%m.%Y %H:%M:%S')
        event_type = random.choice(event_types)
        severity = random.choices(severities, weights=[4, 3, 2, 1])[0]  # Gewichtete Zufallsauswahl
        
        events.append({
            'time': event_time,
            'type': event_type,
            'source': random.choice(sources),
            'target': f"{random.choice(targets)}:{random.choice([22, 80, 443, 3389, 8080])}",
            'status': random.choice(statuses),
            'severity': severity,
            'details': f"Details zum {event_type} Ereignis. Schweregrad: {severity}"
        })
    
    # Sortiere nach Zeit (neueste zuerst)
    events.sort(key=lambda x: datetime.strptime(x['time'], '%d.%m.%Y %H:%M:%S'), reverse=True)
    return events

app = Flask(__name__)

# Konfiguration
HOSTNAME = socket.gethostname()
IP_ADDRESS = socket.gethostbyname(HOSTNAME)
PORT = 5000

def get_network_info():
    """Sammelt Netzwerkinformationen ohne netifaces"""
    net_info = {}
    
    try:
        # Verwende psutil für Netzwerkschnittstellen
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        for iface, addresses in addrs.items():
            iface_info = {
                'ipv4': 'N/A',
                'netmask': 'N/A',
                'broadcast': 'N/A',
                'status': 'Aktiv' if iface in stats and stats[iface].isup else 'Inaktiv',
                'speed': f"{stats[iface].speed}Mbps" if iface in stats and stats[iface].speed > 0 else 'N/A'
            }
            
            # Finde IPv4 Adresse und zugehörige Informationen
            for addr in addresses:
                if addr.family == socket.AF_INET:
                    iface_info['ipv4'] = addr.address
                    if addr.netmask:
                        iface_info['netmask'] = addr.netmask
                    if addr.broadcast:
                        iface_info['broadcast'] = addr.broadcast
            
            net_info[iface] = iface_info
            
    except Exception as e:
        net_info = {'Fehler': f'Konnte Netzwerkinformationen nicht abrufen: {str(e)}'}
    
    return net_info

@app.route('/')
def index():
    # 1. Systeminformationen sammeln
    net_info = get_network_info()
    connections = []
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    try:
        # Aktive Netzwerkverbindungen mit Prozessinformationen
        for conn in psutil.net_connections(kind='inet'):
            if hasattr(conn, 'raddr') and conn.raddr:
                try:
                    process = psutil.Process(conn.pid) if conn.pid else None
                    process_name = process.name() if process and process.is_running() else 'Unbekannt'
                    
                    connections.append({
                        'local': f"{conn.laddr.ip}:{conn.laddr.port}" if hasattr(conn, 'laddr') else 'N/A',
                        'remote': f"{conn.raddr[0]}:{conn.raddr[1]}" if conn.raddr else 'N/A',
                        'status': conn.status,
                        'pid': conn.pid or 'N/A',
                        'process': process_name,
                        'protocol': 'TCP' if conn.type == socket.SOCK_STREAM else 'UDP'
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
    except Exception as e:
        connections = [{'error': str(e)}]
    
    # Generiere Demo-Ereignisse
    security_events = generate_demo_events(50)
    
    # Zähle verschiedene Sicherheitsereignisse
    event_counts = {}
    for event in security_events:
        event_type = event['type']
        event_counts[event_type] = event_counts.get(event_type, 0) + 1
    
    # Systeminformationen
    # Füge das random-Modul zum Template-Kontext hinzu
    data = {
        'random': random,  # Random-Modul für das Template verfügbar machen
        'system': {
            'os': f"{platform.system()} {platform.release()}",
            'hostname': HOSTNAME,
            'python': sys.version.split('\n')[0],
            'zeit': datetime.now().strftime('%d.%m.%Y %H:%M:%S'),
            'uptime': str(datetime.now() - datetime.fromtimestamp(psutil.boot_time())),
            'cpu_usage': cpu_usage,
            'memory': {
                'total': memory.total / (1024**3),  # in GB
                'used': memory.used / (1024**3),    # in GB
                'percent': memory.percent
            },
            'disk': {
                'total': disk.total / (1024**3),    # in GB
                'used': disk.used / (1024**3),      # in GB
                'percent': disk.percent
            }
        },
        'netzwerk': {
            'interfaces': net_info,
            'connections': connections[:50],  # Erhöht auf 50 Verbindungen
            'io_counters': psutil.net_io_counters()._asdict(),
            'total_connections': len(connections)
        },
        'sicherheit': {
            'firewall': 'Aktiv' if os.name == 'nt' and os.system('netsh advfirewall show allprofiles | find "Aktiv"') == 0 else 'Inaktiv',
            'aktuelle_ports': list(set([conn.laddr.port for conn in psutil.net_connections() 
                                      if hasattr(conn, 'laddr') and conn.status == 'LISTEN'])),
            'security_events': security_events[:10],  # Zeige die 10 neuesten Ereignisse
            'event_counts': event_counts
        },
        'metrics': {
            'threats_blocked': random.randint(1000, 2000),
            'threats_detected': random.randint(20, 50),
            'active_attacks': random.randint(1, 10),
            'system_status': 'Aktiv' if cpu_usage < 90 and memory.percent < 90 else 'Ausgelastet',
            'last_scan': (datetime.now() - timedelta(minutes=random.randint(1, 60))).strftime('%H:%M:%S')
        }
    }

    # HTML-Template
    template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>NetzDefender AI Security - Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            :root {
                --primary: #4e73df;
                --success: #1cc88a;
                --info: #36b9cc;
                --warning: #f6c23e;
                --danger: #e74a3b;
                --secondary: #858796;
                --light: #f8f9fc;
                --dark: #5a5c69;
            }
            
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Nunito', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            }
            
            body {
                background-color: #f8f9fc;
                color: #5a5c69;
            }
            
            /* Sidebar */
            .sidebar {
                position: fixed;
                top: 0;
                left: 0;
                bottom: 0;
                width: 250px;
                background: #4e73df;
                color: white;
                padding: 20px 0;
                box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
            }
            
            .sidebar-brand {
                height: 4.375rem;
                text-decoration: none;
                font-size: 1.2rem;
                font-weight: 800;
                padding: 1.5rem 1rem;
                text-align: center;
                letter-spacing: 0.05rem;
                z-index: 1;
                color: #fff;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            
            .sidebar-brand i {
                margin-right: 10px;
                font-size: 1.5rem;
            }
            
            .sidebar-divider {
                border-top: 1px solid rgba(255, 255, 255, 0.15);
                margin: 1rem 0;
            }
            
            .nav-item {
                position: relative;
            }
            
            .nav-link {
                display: block;
                height: 3rem;
                color: rgba(255, 255, 255, 0.8);
                text-decoration: none;
                padding: 0.75rem 1rem;
                font-size: 0.85rem;
                font-weight: 600;
                transition: all 0.3s;
            }
            
            .nav-link i {
                margin-right: 0.5rem;
                width: 1.5rem;
                text-align: center;
            }
            
            .nav-link:hover, .nav-link.active {
                color: #fff;
                background: rgba(255, 255, 255, 0.1);
            }
            
            /* Topbar */
            .topbar {
                height: 4.375rem;
                box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
                background-color: #fff;
                position: fixed;
                top: 0;
                right: 0;
                left: 250px;
                z-index: 100;
                padding: 0 20px;
                display: flex;
                align-items: center;
                justify-content: flex-end;
            }
            
            .topbar-divider {
                width: 0;
                border-right: 1px solid #e3e6f0;
                height: calc(4.375rem - 2rem);
                margin: 0 1rem;
            }
            
            .nav-item.dropdown {
                position: relative;
            }
            
            .dropdown-toggle {
                display: flex;
                align-items: center;
                color: #d1d3e2;
                text-decoration: none;
                font-weight: 600;
                font-size: 0.9rem;
            }
            
            .dropdown-toggle img {
                height: 2rem;
                width: 2rem;
                border-radius: 50%;
                margin-right: 0.5rem;
            }
            
            /* Main Content */
            .container-fluid {
                margin-left: 250px;
                margin-top: 4.375rem;
                padding: 20px;
            }
            
            /* Cards */
            .card {
                border: none;
                border-radius: 0.35rem;
                box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
                margin-bottom: 1.5rem;
            }
            
            .card-header {
                background-color: #f8f9fc;
                border-bottom: 1px solid #e3e6f0;
                padding: 1rem 1.25rem;
                font-weight: 700;
                color: #4e73df;
            }
            
            .card-body {
                padding: 1.25rem;
            }
            
            /* Stats Cards */
            .card-stats {
                border-left: 0.25rem solid #4e73df;
            }
            
            .card-stats.primary {
                border-left-color: #4e73df;
            }
            
            .card-stats.success {
                border-left-color: #1cc88a;
            }
            
            .card-stats.info {
                border-left-color: #36b9cc;
            }
            
            .card-stats.warning {
                border-left-color: #f6c23e;
            }
            
            .text-xs {
                font-size: 0.7rem;
            }
            
            .text-primary {
                color: #4e73df !important;
            }
            
            .text-success {
                color: #1cc88a !important;
            }
            
            .text-info {
                color: #36b9cc !important;
            }
            
            .text-warning {
                color: #f6c23e !important;
            }
            
            .h5 {
                font-size: 1.25rem;
            }
            
            .mb-0 {
                margin-bottom: 0 !important;
            }
            
            .font-weight-bold {
                font-weight: 700 !important;
            }
            
            .text-uppercase {
                text-transform: uppercase !important;
            }
            
            .text-gray-800 {
                color: #5a5c69 !important;
            }
            
            .small {
                font-size: 80%;
                font-weight: 400;
            }
            
            /* Tables */
            .table {
                width: 100%;
                margin-bottom: 1rem;
                color: #858796;
                border-collapse: collapse;
            }
            
            .table th,
            .table td {
                padding: 0.75rem;
                vertical-align: top;
                border-top: 1px solid #e3e6f0;
            }
            
            .table thead th {
                vertical-align: bottom;
                border-bottom: 2px solid #e3e6f0;
                background-color: #f8f9fc;
                color: #4e73df;
                font-weight: 700;
                text-transform: uppercase;
                font-size: 0.7rem;
                letter-spacing: 0.04em;
            }
            
            .badge {
                display: inline-block;
                padding: 0.35em 0.65em;
                font-size: 75%;
                font-weight: 700;
                line-height: 1;
                text-align: center;
                white-space: nowrap;
                vertical-align: baseline;
                border-radius: 0.35rem;
            }
            
            .badge-danger {
                color: #fff;
                background-color: #e74a3b;
            }
            
            .badge-warning {
                color: #fff;
                background-color: #f6c23e;
            }
            
            .badge-success {
                color: #fff;
                background-color: #1cc88a;
            }
            
            /* Responsive */
            @media (max-width: 768px) {
                .sidebar {
                    width: 100%;
                    height: auto;
                    position: relative;
                }
                .container-fluid {
                    margin-left: 0;
                    margin-top: 0;
                }
                .topbar {
                    left: 0;
                }
            }
            
            .container {
                max-width: 1200px;
                margin: 0 auto;
            }
            .card { 
                background: white;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .interface { 
                margin-bottom: 15px; 
                padding: 15px;
                background: #f9f9f9; 
                border-radius: 6px;
                border-left: 4px solid #4CAF50;
            }
            .connection { 
                font-family: 'Consolas', 'Monaco', monospace; 
                margin: 8px 0;
                padding: 8px;
                background: #f0f0f0;
                border-radius: 4px;
                font-size: 0.9em;
            }
            .security-alert { 
                color: #d32f2f; 
                font-weight: bold;
                padding: 10px;
                background: #ffebee;
                border-radius: 4px;
                margin: 5px 0;
            }
            h1, h2 { 
                color: #2c3e50;
                margin-top: 0;
            }
            h1 { 
                border-bottom: 2px solid #eee;
                padding-bottom: 10px;
                margin-bottom: 20px;
            }
            .status-badge {
                display: inline-block;
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 0.8em;
                font-weight: bold;
                margin-left: 10px;
            }
            .status-active {
                background: #e8f5e9;
                color: #2e7d32;
            }
            .status-inactive {
                background: #ffebee;
                color: #c62828;
            }
            .grid {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
                gap: 20px;
                margin-bottom: 20px;
            }
            @media (max-width: 768px) {
                .grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>
    <body>
        <!-- Event Details Modal -->
        <div class="modal fade" id="eventDetailsModal" tabindex="-1" aria-labelledby="eventDetailsModalLabel" aria-hidden="true">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header bg-primary text-white">
                        <h5 class="modal-title" id="eventDetailsModalLabel">Ereignis-Details</h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body" id="eventDetailsContent">
                        <!-- Content will be loaded dynamically -->
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Schließen</button>
                        <button type="button" class="btn btn-primary" id="exportEventBtn">
                            <i class="fas fa-download me-1"></i> Exportieren
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Security Events Table -->
        <div class="card shadow mb-4">
            <div class="card-header py-3 d-flex justify-content-between align-items-center">
                <h6 class="m-0 font-weight-bold text-primary">Letzte Sicherheitsereignisse</h6>
                <div class="d-flex
                    <div class="input-group input-group-sm" style="width: 250px;">
                        <input type="text" class="form-control" id="eventSearch" placeholder="Ereignisse durchsuchen..." onkeyup="filterEvents()">
                        <button class="btn btn-outline-secondary" type="button" onclick="filterEvents()">
                            <i class="fas fa-search"></i>
                        </button>
                    </div>
                    <div class="btn-group ms-2" role="group">
                        <button type="button" class="btn btn-sm btn-outline-secondary" onclick="refreshEvents()">
                            <i class="fas fa-sync-alt"></i> Aktualisieren
                        </button>
                        <button type="button" class="btn btn-sm btn-outline-secondary">
                            <i class="fas fa-download"></i> Exportieren
                        </button>
                    </div>
                </div>
            </div>
            <div class="card-body">
                <!-- Severity Filter -->
                <div class="btn-group btn-group-sm mb-3" role="group">
                    <button type="button" class="btn btn-outline-primary active" data-severity="all">Alle</button>
                    <button type="button" class="btn btn-outline-danger" data-severity="Hoch">Hoch</button>
                    <button type="button" class="btn btn-outline-warning" data-severity="Mittel">Mittel</button>
                    <button type="button" class="btn btn-outline-info" data-severity="Niedrig">Niedrig</button>
                    <button type="button" class="btn btn-outline-secondary" data-severity="Info">Info</button>
                </div>
                
                <!-- Events Table -->
                <div class="table-responsive">
                    <table class="table table-bordered table-hover" id="securityEventsTable" width="100%" cellspacing="0">
                        <thead class="table-light">
                            <tr>
                                <th>Zeit</th>
                                <th>Typ</th>
                                <th>Quelle</th>
                                <th>Ziel</th>
                                <th>Protokoll</th>
                                <th>Schweregrad</th>
                                <th>Status</th>
                                <th>Aktionen</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for event in security_events %}
                            <tr class="event-row" data-severity="{{ event.severity }}">
                                <td>{{ event.time }}</td>
                                <td>
                                    <span class="badge bg-{{ 'danger' if event.type == 'Angriff' else 'warning' if event.type == 'Warnung' else 'info' }}">
                                        {{ event.type }}
                                    </span>
                                </td>
                                <td>
                                    <div class="d-flex align-items-center">
                                        <i class="fas fa-globe me-2"></i>
                                        <span class="text-monospace">{{ event.source_ip }}</span>
                                        <button class="btn btn-link btn-sm p-0 ms-1 btn-copy" data-clipboard-text="{{ event.source_ip }}" data-bs-toggle="tooltip" title="In die Zwischenablage kopieren">
                                            <i class="far fa-copy"></i>
                                        </button>
                                    </div>
                                </td>
                                <td>{{ event.target }}</td>
                                <td>{{ event.protocol or 'N/A' }}</td>
                                <td>
                                    {% if event.severity == 'Hoch' %}
                                        <span class="badge bg-danger">Hoch</span>
                                    {% elif event.severity == 'Mittel' %}
                                        <span class="badge bg-warning text-dark">Mittel</span>
                                    {% elif event.severity == 'Niedrig' %}
                                        <span class="badge bg-info">Niedrig</span>
                                    {% else %}
                                        <span class="badge bg-secondary">Info</span>
                                    {% endif %}
                                </td>
                                <td>
                                    {% if event.status == 'Blockiert' %}
                                        <span class="badge bg-success">Blockiert</span>
                                    {% elif event.status == 'Erlaubt' %}
                                        <span class="badge bg-info">Erlaubt</span>
                                    {% else %}
                                        <span class="badge bg-secondary">{{ event.status }}</span>
                                    {% endif %}
                                </td>
                                <td>
                                    <div class="btn-group btn-group-sm">
                                        <button class="btn btn-outline-primary" onclick="showEventDetails({{ event|tojson|safe }})" data-bs-toggle="tooltip" title="Details anzeigen">
                                            <i class="fas fa-eye"></i>
                                        </button>
                                        <button class="btn btn-outline-danger" onclick="blockIP('{{ event.source_ip }}')" data-bs-toggle="tooltip" title="IP blockieren">
                                            <i class="fas fa-ban"></i>
                                        </button>
                                        <button class="btn btn-outline-success" onclick="whitelistIP('{{ event.source_ip }}')" data-bs-toggle="tooltip" title="Zur Whitelist hinzufügen">
                                            <i class="fas fa-check"></i>
                                        </button>
                                    </div>
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
                
                <!-- Table Footer -->
                <div class="d-flex justify-content-between align-items-center mt-3">
                    <div class="text-muted small">
                        Zeige <span id="showingCount">{{ security_events|length }}</span> von <span id="totalCount">{{ security_events|length }}</span> Einträgen
                    </div>
                    <nav>
                        <ul class="pagination pagination-sm mb-0">
                            <li class="page-item disabled">
                                <a class="page-link" href="#" tabindex="-1" aria-disabled="true">Zurück</a>
                            </li>
                            <li class="page-item active"><a class="page-link" href="#">1</a></li>
                            <li class="page-item"><a class="page-link" href="#">2</a></li>
                            <li class="page-item"><a class="page-link" href="#">3</a></li>
                            <li class="page-item">
                                <a class="page-link" href="#">Weiter</a>
                            </li>
                        </ul>
                    </nav>
                </div>
            </div>
        </div>

        <!-- Sidebar -->
        <div class="sidebar">
            <a class="sidebar-brand" href="#">
                <i class="fas fa-shield-alt"></i>
                <span>NetzDefender</span>
            </a>
            <div class="sidebar-divider"></div>
            <div class="nav-item">
                <a class="nav-link active" href="#">
                    <i class="fas fa-fw fa-tachometer-alt"></i>
                    <span>Dashboard</span>
                </a>
            </div>
            <div class="nav-item">
                <a class="nav-link" href="#">
                    <i class="fas fa-fw fa-network-wired"></i>
                    <span>Netzwerk</span>
                </a>
            </div>
            <div class="nav-item">
                <a class="nav-link" href="#">
                    <i class="fas fa-fw fa-shield-alt"></i>
                    <span>Sicherheit</span>
                </a>
            </div>
            <div class="nav-item">
                <a class="nav-link" href="#">
                    <i class="fas fa-fw fa-list"></i>
                    <span>Ereignisse</span>
                </a>
            </div>
            <div class="nav-item">
                <a class="nav-link" href="#">
                    <i class="fas fa-fw fa-cog"></i>
                    <span>Einstellungen</span>
                </a>
            </div>
        </div>

        <!-- Topbar -->
        <nav class="topbar">
            <div class="nav-item dropdown no-arrow">
                <a class="dropdown-toggle" href="#" role="button" data-toggle="dropdown" aria-haspopup="true" aria-expanded="false">
                    <img class="img-profile rounded-circle" src="https://source.unsplash.com/QAB-WJcbgJk/60x60">
                    <span class="ml-2 d-none d-lg-inline text-gray-600 small">Admin</span>
                </a>
            </div>
        </nav>

        <!-- Custom scripts for all pages-->
        <script src="js/sb-admin-2.min.js"></script>
        
        <!-- Clipboard.js -->
        <script src="https://cdnjs.cloudflare.com/ajax/libs/clipboard.js/2.0.8/clipboard.min.js"></script>
        
        <script>
            // Initialize clipboard.js
            new ClipboardJS('.btn-copy');
            
            // Show toast notification when copying
            document.querySelectorAll('.btn-copy').forEach(btn => {
                btn.addEventListener('click', function() {
                    showToast('In die Zwischenablage kopiert!', 'success');
                });
            });
            
            // Filter events by severity
            document.querySelectorAll('[data-severity]').forEach(item => {
                item.addEventListener('click', function(e) {
                    e.preventDefault();
                    const severity = this.getAttribute('data-severity');
                    
                    // Update active state
                    document.querySelectorAll('[data-severity]').forEach(i => {
                        i.classList.remove('active');
                    });
                    this.classList.add('active');
                    
                    // Filter rows
                    const rows = document.querySelectorAll('.event-row');
                    let visibleCount = 0;
                    
                    rows.forEach(row => {
                        if (severity === 'all' || row.getAttribute('data-severity') === severity) {
                            row.style.display = '';
                            visibleCount++;
                        } else {
                            row.style.display = 'none';
                        }
                    });
                    
                    updateRowCount(visibleCount);
                });
            });
            
            // Filter events by search term
            function filterEvents() {
                const input = document.getElementById('eventSearch');
                const filter = input.value.toLowerCase();
                const rows = document.querySelectorAll('.event-row');
                let visibleCount = 0;
                
                rows.forEach(row => {
                    const text = row.textContent.toLowerCase();
                    if (text.includes(filter)) {
                        row.style.display = '';
                        visibleCount++;
                    } else {
                        row.style.display = 'none';
                    }
                });
                
                updateRowCount(visibleCount);
            }
            
            // Update the visible row count
            function updateRowCount(visibleCount) {
                const totalCount = document.getElementById('totalCount').textContent;
                document.getElementById('showingCount').textContent = visibleCount;
                
                // Update pagination state
                const pagination = document.querySelector('.pagination');
                if (visibleCount === 0) {
                    pagination?.classList.add('d-none');
                } else {
                    pagination?.classList.remove('d-none');
                }
            }
            
            // Refresh events (placeholder for actual refresh)
            function refreshEvents() {
                // In a real app, this would fetch new events from the server
                const btn = document.querySelector('button[onclick="refreshEvents()"]');
                const icon = btn.querySelector('i');
                const originalClass = icon.className;
                
                // Show loading state
                btn.disabled = true;
                icon.className = 'fas fa-spinner fa-spin';
                
                // Simulate API call
                setTimeout(() => {
                    // Reset button state
                    btn.disabled = false;
                    icon.className = originalClass;
                    
                    // Show success message
                    showToast('Ereignisse wurden aktualisiert', 'success');
                }, 1000);
            }
            
            // Show event details modal
            function showEventDetails(event) {
                const modal = new bootstrap.Modal(document.getElementById('eventDetailsModal'));
                const content = `
                    <div class="row mb-4">
                        <div class="col-md-6">
                            <h6 class="font-weight-bold">Allgemeine Informationen</h6>
                            <table class="table table-sm">
                                <tr>
                                    <th width="40%">Zeit:</th>
                                    <td>${event.time}</td>
                                </tr>
                                <tr>
                                    <th>Typ:</th>
                                    <td>${event.type}</td>
                                </tr>
                                <tr>
                                    <th>Schweregrad:</th>
                                    <td>${event.severity}</td>
                                </tr>
                                <tr>
                                    <th>Status:</th>
                                    <td>${event.status}</td>
                                </tr>
                            </table>
                        </div>
                        <div class="col-md-6">
                            <h6 class="font-weight-bold">Verbindungsdetails</h6>
                            <table class="table table-sm">
                                <tr>
                                    <th width="40%">Quell-IP:</th>
                                    <td>${event.source_ip}</td>
                                </tr>
                                <tr>
                                    <th>Ziel:</th>
                                    <td>${event.target}</td>
                                </tr>
                                <tr>
                                    <th>Protokoll:</th>
                                    <td>${event.protocol || 'N/A'}</td>
                                </tr>
                            </table>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-12">
                            <h6 class="font-weight-bold">Beschreibung</h6>
                            <div class="alert alert-light">
                                ${event.details}
                            </div>
                        </div>
                    </div>
                `;
                
                document.getElementById('eventDetailsContent').innerHTML = content;
                modal.show();
            }
            
            // Block IP address
            function blockIP(ip) {
                if (confirm(`Möchten Sie die IP-Adresse ${ip} wirklich blockieren?`)) {
                    // In a real application, this would make an API call
                    console.log(`Blocking IP: ${ip}`);
                    showToast(`IP ${ip} wurde blockiert`, 'success');
                }
            }
            
            // Whitelist IP address
            function whitelistIP(ip) {
                if (confirm(`Möchten Sie die IP-Adresse ${ip} zur Whitelist hinzufügen?`)) {
                    // In a real application, this would make an API call
                    console.log(`Whitelisting IP: ${ip}`);
                    showToast(`IP ${ip} wurde zur Whitelist hinzugefügt`, 'success');
                }
            }
            
            // Show toast notification
            function showToast(message, type = 'info') {
                const toast = document.createElement('div');
                toast.className = `toast bg-${type} text-white`;
                toast.style.position = 'fixed';
                toast.style.bottom = '20px';
                toast.style.right = '20px';
                toast.style.zIndex = '1100';
                toast.innerHTML = `
                    <div class="toast-body d-flex justify-content-between align-items-center">
                        <span>${message}</span>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast" aria-label="Close"></button>
                    </div>
                `;
                
                document.body.appendChild(toast);
                const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
                bsToast.show();
                
                toast.addEventListener('hidden.bs.toast', function() {
                    document.body.removeChild(toast);
                });
            }
            
            // Initialize tooltips
            document.addEventListener('DOMContentLoaded', function() {
                // Initialize Bootstrap tooltips
                var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
                var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
                    return new bootstrap.Tooltip(tooltipTriggerEl);
                });
            });
        </script>

        <!-- Main Content -->
        <div class="container-fluid">
            <!-- Page Heading -->
            <div class="d-sm-flex align-items-center justify-content-between mb-4">
                <h1 class="h3 mb-0 text-gray-800">Dashboard</h1>
            </div>

            <!-- Content Row -->
            <div class="row">
                <!-- Angriffe Blockiert Card -->
                <div class="col-xl-3 col-md-6 mb-4">
                    <div class="card border-left-primary shadow h-100 py-2">
                        <div class="card-body">
                            <div class="row no-gutters align-items-center">
                                <div class="col mr-2">
                                    <div class="text-xs font-weight-bold text-primary text-uppercase mb-1">
                                        Angriffe blockiert</div>
                                    <div class="h5 mb-0 font-weight-bold text-gray-800">{{ "{:,}".format(metrics.threats_blocked) }}</div>
                                    <div class="mt-1 text-xs text-muted">
                                        <i class="fas fa-arrow-up text-success"></i> {{ random.randint(5, 50) }} in der letzten Stunde
                                    </div>
                                </div>
                                <div class="col-auto">
                                    <i class="fas fa-shield-alt fa-2x text-gray-300"></i>
                                </div>
                            </div>
                            <div class="mt-2">
                                <div class="progress progress-sm">
                                    <div class="progress-bar bg-primary" role="progressbar" 
                                         style="width: {{ random.randint(70, 100) }}%" 
                                         aria-valuenow="{{ random.randint(70, 100) }}" 
                                         aria-valuemin="0" 
                                         aria-valuemax="100"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Aktive Bedrohungen Card -->
                <div class="col-xl-3 col-md-6 mb-4">
                    <div class="card border-left-danger shadow h-100 py-2">
                        <div class="card-body">
                            <div class="row no-gutters align-items-center">
                                <div class="col mr-2">
                                    <div class="text-xs font-weight-bold text-danger text-uppercase mb-1">
                                        Aktive Bedrohungen</div>
                                    <div class="h5 mb-0 font-weight-bold text-gray-800">{{ metrics.active_attacks }}</div>
                                    <div class="mt-1 text-xs text-muted">
                                        <i class="fas fa-{{ 'arrow-up text-danger' if metrics.active_attacks > 5 else 'arrow-down text-success' }}"></i>
                                        {{ 'Erhöht' if metrics.active_attacks > 5 else 'Stabil' }} gegenüber gestern
                                    </div>
                                </div>
                                <div class="col-auto">
                                    <i class="fas fa-exclamation-triangle fa-2x text-gray-300"></i>
                                </div>
                            </div>
                            <div class="mt-2">
                                <span class="badge badge-{{ 'danger' if metrics.active_attacks > 5 else 'success' }} p-1">
                                    {{ 'Kritisch' if metrics.active_attacks > 5 else 'Normal' }}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Systemauslastung Card -->
                <div class="col-xl-3 col-md-6 mb-4">
                    <div class="card border-left-{{ 'warning' if system.cpu_usage > 80 or system.memory.percent > 80 else 'success' }} shadow h-100 py-2">
                        <div class="card-body">
                            <div class="row no-gutters align-items-center">
                                <div class="col mr-2">
                                    <div class="text-xs font-weight-bold text-{{ 'warning' if system.cpu_usage > 80 or system.memory.percent > 80 else 'success' }} text-uppercase mb-1">
                                        Systemauslastung</div>
                                    <div class="h5 mb-0 font-weight-bold text-gray-800">
                                        CPU: {{ "%.1f"|format(system.cpu_usage) }}% | RAM: {{ system.memory.percent }}%
                                    </div>
                                    <div class="mt-1 text-xs text-muted">
                                        Letzte Prüfung: {{ metrics.last_scan }}
                                    </div>
                                </div>
                                <div class="col-auto">
                                    <div class="spinner-border text-{{ 'warning' if system.cpu_usage > 80 or system.memory.percent > 80 else 'success' }}" role="status">
                                        <span class="sr-only">Lädt...</span>
                                    </div>
                                </div>
                            </div>
                            <div class="mt-2">
                                <div class="progress" style="height: 5px;">
                                    <div class="progress-bar bg-{{ 'danger' if system.cpu_usage > 80 else 'info' }}" 
                                         role="progressbar" 
                                         style="width: {{ system.cpu_usage }}%" 
                                         aria-valuenow="{{ system.cpu_usage }}" 
                                         aria-valuemin="0" 
                                         aria-valuemax="100"></div>
                                </div>
                                <div class="progress mt-1" style="height: 5px;">
                                    <div class="progress-bar bg-{{ 'warning' if system.memory.percent > 80 else 'success' }}" 
                                         role="progressbar" 
                                         style="width: {{ system.memory.percent }}%" 
                                         aria-valuenow="{{ system.memory.percent }}" 
                                         aria-valuemin="0" 
                                         aria-valuemax="100"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Netzwerkstatus Card -->
                <div class="col-xl-3 col-md-6 mb-4">
                    <div class="card border-left-{{ 'success' if netzwerk.total_connections < 100 else 'warning' }} shadow h-100 py-2">
                        <div class="card-body">
                            <div class="row no-gutters align-items-center">
                                <div class="col mr-2">
                                    <div class="text-xs font-weight-bold text-{{ 'success' if netzwerk.total_connections < 100 else 'warning' }} text-uppercase mb-1">
                                        Netzwerkstatus</div>
                                    <div class="h5 mb-0 font-weight-bold text-gray-800">
                                        {{ netzwerk.total_connections }} Verbindungen
                                    </div>
                                    <div class="mt-1 text-xs text-muted">
                                        {{ netzwerk.connections|selectattr('protocol', 'equalto', 'TCP')|list|length }} TCP | 
                                        {{ netzwerk.connections|selectattr('protocol', 'equalto', 'UDP')|list|length }} UDP
                                    </div>
                                </div>
                                <div class="col-auto">
                                    <i class="fas fa-network-wired fa-2x text-gray-300"></i>
                                </div>
                            </div>
                            <div class="mt-2">
                                <span class="badge badge-{{ 'success' if netzwerk.total_connections < 100 else 'warning' }} p-1">
                                    {{ 'Normal' if netzwerk.total_connections < 100 else 'Ausgelastet' }}
                                </span>
                                <span class="badge badge-info p-1 ml-1" data-toggle="tooltip" title="Firewall Status">
                                    {{ sicherheit.firewall }}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Content Row -->
            <div class="row">
                <!-- Angriffe nach Typ -->
                <div class="col-xl-8 col-lg-7">
                    <div class="card shadow mb-4">
                        <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between">
                            <h6 class="m-0 font-weight-bold text-primary">Angriffe nach Typ</h6>
                        </div>
                        <div class="card-body">
                            <div class="chart-area">
                                <canvas id="attackChart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Netzwerkverkehr -->
                <div class="col-xl-4 col-lg-5">
                    <div class="card shadow mb-4">
                        <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between">
                            <h6 class="m-0 font-weight-bold text-primary">Netzwerkverkehr</h6>
                        </div>
                        <div class="card-body">
                            <div class="chart-pie pt-4 pb-2">
                                <canvas id="trafficChart"></canvas>
                            </div>
                            <div class="mt-4 text-center small">
                                <span class="mr-2">
                                    <i class="fas fa-circle text-primary"></i> HTTP (80)
                                </span>
                                <span class="mr-2">
                                    <i class="fas fa-circle text-success"></i> HTTPS (443)
                                </span>
                                <span class="mr-2">
                                    <i class="fas fa-circle text-info"></i> Andere
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Letzte Ereignisse -->
            <div class="card shadow mb-4">
                <div class="card-header py-3 d-flex justify-content-between align-items-center">
                    <h6 class="m-0 font-weight-bold text-primary">Letzte Sicherheitsereignisse</h6>
                    <div class="d-flex gap-2">
                        <div class="input-group input-group-sm" style="width: 200px;">
                            <input type="text" id="eventSearch" class="form-control form-control-sm" placeholder="Suchen..." onkeyup="filterEvents()">
                            <div class="input-group-append">
                                <span class="input-group-text"><i class="fas fa-search"></i></span>
                            </div>
                        </div>
                        <div class="dropdown">
                            <button class="btn btn-sm btn-outline-secondary dropdown-toggle" type="button" id="severityFilter" data-toggle="dropdown" aria-haspopup="true" aria-expanded="false">
                                <i class="fas fa-filter"></i> Schweregrad
                            </button>
                            <div class="dropdown-menu dropdown-menu-right" aria-labelledby="severityFilter">
                                <a class="dropdown-item active" href="#" data-severity="all">Alle anzeigen</a>
                                <div class="dropdown-divider"></div>
                                <a class="dropdown-item" href="#" data-severity="Hoch">
                                    <span class="badge badge-danger mr-2">Hoch</span> Hoch
                                </a>
                                <a class="dropdown-item" href="#" data-severity="Mittel">
                                    <span class="badge badge-warning mr-2">Mittel</span> Mittel
                                </a>
                                <a class="dropdown-item" href="#" data-severity="Niedrig">
                                    <span class="badge badge-info mr-2">Niedrig</span> Niedrig
                                </a>
                            </div>
                        </div>
                        <button class="btn btn-sm btn-primary" onclick="refreshEvents()">
                            <i class="fas fa-sync-alt"></i> Aktualisieren
                        </button>
                    </div>
                </div>
                <div class="card-body">
                    <div class="table-responsive">
                        <table class="table table-bordered table-hover" width="100%" cellspacing="0" id="securityEventsTable">
                            <thead class="thead-light">
                                <tr>
                                    <th style="cursor: pointer;" onclick="sortTable(0, 'time')">
                                        Zeit <i class="fas fa-sort"></i>
                                    </th>
                                    <th style="cursor: pointer;" onclick="sortTable(1, 'type')">
                                        Typ <i class="fas fa-sort"></i>
                                    </th>
                                    <th style="cursor: pointer;" onclick="sortTable(2, 'ip')">
                                        Quell-IP <i class="fas fa-sort"></i>
                                    </th>
                                    <th>Ziel</th>
                                    <th style="cursor: pointer;" onclick="sortTable(4, 'status')">
                                        Status <i class="fas fa-sort"></i>
                                    </th>
                                    <th style="cursor: pointer;" onclick="sortTable(5, 'severity')">
                                        Schwere <i class="fas fa-sort"></i>
                                    </th>
                                    <th>Aktionen</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for event in sicherheit.security_events %}
                                <tr class="event-row" 
                                    data-severity="{{ event.severity }}" 
                                    data-type="{{ event.type }}" 
                                    data-status="{{ event.status }}">
                                    <td data-sort="{{ event.timestamp }}">
                                        <i class="far fa-clock text-gray-500 mr-1"></i>
                                        {{ event.time }}
                                    </td>
                                    <td>
                                        {% if event.type == 'Brute-Force' %}
                                            <i class="fas fa-hammer text-danger mr-1"></i>
                                        {% elif event.type == 'Malware' %}
                                            <i class="fas fa-virus text-warning mr-1"></i>
                                        {% elif event.type == 'Port-Scan' %}
                                            <i class="fas fa-search-plus text-info mr-1"></i>
                                        {% else %}
                                            <i class="fas fa-exclamation-circle mr-1"></i>
                                        {% endif %}
                                        {{ event.type }}
                                    </td>
                                    <td>
                                        <span class="font-weight-bold">{{ event.source_ip }}</span>
                                        <button class="btn btn-sm btn-outline-secondary btn-copy ml-1" 
                                                data-clipboard-text="{{ event.source_ip }}" 
                                                title="IP kopieren">
                                            <i class="far fa-copy"></i>
                                        </button>
                                        <a href="https://www.abuseipdb.com/check/{{ event.source_ip }}" target="_blank" 
                                           class="btn btn-sm btn-outline-primary ml-1" title="IP überprüfen">
                                            <i class="fas fa-search"></i>
                                        </a>
                                    </td>
                                    <td>
                                        <span class="text-truncate d-inline-block" style="max-width: 150px;" 
                                              title="{{ event.target }}">
                                            {{ event.target }}
                                        </span>
                                    </td>
                                    <td>
                                        <span class="badge badge-{{ 'success' if event.status == 'Blockiert' else 'danger' }} p-1">
                                            {{ event.status }}
                                        </span>
                                    </td>
                                    <td>
                                        {% if event.severity == 'Hoch' %}
                                            <span class="badge badge-danger p-1">
                                                <i class="fas fa-exclamation-triangle"></i> Hoch
                                            </span>
                                        {% elif event.severity == 'Mittel' %}
                                            <span class="badge badge-warning p-1">
                                                <i class="fas fa-exclamation-circle"></i> Mittel
                                            </span>
                                        {% else %}
                                            <span class="badge badge-info p-1">
                                                <i class="fas fa-info-circle"></i> Niedrig
                                            </span>
                                        {% endif %}
                                    </td>
                                    <td class="text-nowrap">
                                        <button class="btn btn-sm btn-outline-primary" 
                                                onclick="showEventDetails({{ event | tojson | safe }})" 
                                                title="Details anzeigen">
                                            <i class="fas fa-eye"></i>
                                        </button>
                                        <button class="btn btn-sm btn-outline-success" 
                                                onclick="whitelistIP('{{ event.source_ip }}')" 
                                                title="IP zur Whitelist hinzufügen">
                                            <i class="fas fa-check"></i>
                                        </button>
                                        <button class="btn btn-sm btn-outline-danger" 
                                                onclick="blockIP('{{ event.source_ip }}')" 
                                                title="IP blockieren">
                                            <i class="fas fa-ban"></i>
                                        </button>
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                    <div class="d-flex justify-content-between align-items-center mt-3">
                        <div class="text-muted small">
                            Zeige <span id="showingCount">{{ sicherheit.security_events|length }}</span> von 
                            <span id="totalCount">{{ sicherheit.security_events|length }}</span> Einträgen
                        </div>
                        <nav>
                            <ul class="pagination pagination-sm mb-0">
                                <li class="page-item disabled">
                                    <a class="page-link" href="#" tabindex="-1">Vorherige</a>
                                </li>
                                <li class="page-item active"><a class="page-link" href="#">1</a></li>
                                <li class="page-item"><a class="page-link" href="#">2</a></li>
                                <li class="page-item"><a class="page-link" href="#">3</a></li>
                                <li class="page-item">
                                    <a class="page-link" href="#">Nächste</a>
                                </li>
                            </ul>
                        </nav>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2>🌐 Netzwerkschnittstellen</h2>
                <div class="grid">
                    {% for iface, data in netzwerk.interfaces.items() %}
                    <div class="interface">
                        <h3>{{ iface }} 
                            <span class="status-badge {% if data.status == 'Aktiv' %}status-active{% else %}status-inactive{% endif %}">
                                {{ data.status }}
                            </span>
                        </h3>
                        <p><strong>IPv4:</strong> {{ data.ipv4 }}</p>
                        <p><strong>Netmask:</strong> {{ data.netmask }}</p>
                        {% if data.broadcast != 'N/A' %}
                        <p><strong>Broadcast:</strong> {{ data.broadcast }}</p>
                        {% endif %}
                        {% if data.speed != 'N/A' %}
                        <p><strong>Geschwindigkeit:</strong> {{ data.speed }}</p>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>
                
                <h3>📶 Netzwerkstatistik</h3>
                <div class="grid">
                    <div>
                        <p><strong>Gesendet:</strong> {{ "%.2f"|format(netzwerk.io_counters.bytes_sent/1024/1024) }} MB</p>
                        <p><strong>Empfangen:</strong> {{ "%.2f"|format(netzwerk.io_counters.bytes_recv/1024/1024) }} MB</p>
                    </div>
                    <div>
                        <p><strong>Pakete gesendet:</strong> {{ netzwerk.io_counters.packets_sent }}</p>
                        <p><strong>Pakete empfangen:</strong> {{ netzwerk.io_counters.packets_recv }}</p>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>🔗 Aktive Verbindungen</h2>
                {% for conn in netzwerk.connections %}
                <div class="connection">
                    🔄 {{ conn.local }} → {{ conn.remote }} 
                    <span style="color: #666;">({{ conn.status }})</span>
                    {% if conn.pid != 'N/A' %}
                    <span style="float: right;">[PID: {{ conn.pid }}]</span>
                    {% endif %}
                </div>
                {% else %}
                <p>Keine aktiven Verbindungen gefunden.</p>
                {% endfor %}
            </div>
            
            <div class="card">
                <h2>🔒 Sicherheitsstatus</h2>
                <p><strong>Firewall:</strong> 
                    <span class="status-badge {% if sicherheit.firewall == 'Aktiv' %}status-active{% else %}status-inactive{% endif %}">
                        {{ sicherheit.firewall }}
                    </span>
                </p>
                
                <p><strong>Offene Ports:</strong></p>
                <div style="display: flex; flex-wrap: wrap; gap: 5px; margin: 10px 0;">
                    {% for port in sicherheit.aktuelle_ports|sort %}
                    <span style="padding: 3px 8px; background: #e3f2fd; border-radius: 4px;">
                        {{ port }}
                    </span>
                    {% endfor %}
                </div>
                
                {% if 22 in sicherheit.aktuelle_ports %}
                <div class="security-alert">
                    ⚠️ WARNUNG: SSH-Port (22) ist geöffnet! Stellen Sie sicher, dass dies erforderlich ist.
                </div>
                {% endif %}
                
                {% if 3389 in sicherheit.aktuelle_ports %}
                <div class="security-alert">
                    ⚠️ WARNUNG: RDP-Port (3389) ist geöffnet! Dies könnte ein Sicherheitsrisiko darstellen.
                </div>
                {% endif %}
                
                {% if 80 in sicherheit.aktuelle_ports or 443 in sicherheit.aktuelle_ports %}
                <div style="background: #e8f5e9; padding: 10px; border-radius: 4px; margin-top: 10px;">
                    ℹ️ Web-Server läuft auf Port {% if 80 in sicherheit.aktuelle_ports %}80 (HTTP){% endif %}{% if 80 in sicherheit.aktuelle_ports and 443 in sicherheit.aktuelle_ports %} und {% endif %}{% if 443 in sicherheit.aktuelle_ports %}443 (HTTPS){% endif %}
                </div>
                {% endif %}
            </div>
            
            <div style="text-align: center; margin: 30px 0; color: #777; font-size: 0.9em;">
                Netzwerk-Sicherheitsüberwachung | Letzte Aktualisierung: {{ system.zeit }}
            </div>
        </div>
    </body>
    </html>
    """
    
    # Füge Chart.js Initialisierung hinzu
    template += """
    <script>
        // Angriffe nach Typ - Liniendiagramm
        var ctx = document.getElementById('attackChart').getContext('2d');
        var attackChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00'],
                datasets: [{
                    label: 'Port Scans',
                    data: [5, 12, 8, 15, 10, 7, 3],
                    borderColor: '#4e73df',
                    backgroundColor: 'rgba(78, 115, 223, 0.05)',
                    tension: 0.3,
                    fill: true
                }, {
                    label: 'Brute-Force',
                    data: [2, 5, 3, 8, 12, 4, 2],
                    borderColor: '#e74a3b',
                    backgroundColor: 'rgba(231, 74, 59, 0.05)',
                    tension: 0.3,
                    fill: true
                }, {
                    label: 'DDoS',
                    data: [0, 1, 0, 2, 5, 1, 0],
                    borderColor: '#f6c23e',
                    backgroundColor: 'rgba(246, 194, 62, 0.05)',
                    tension: 0.3,
                    fill: true
                }]
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });

        // Netzwerkverkehr - Kuchendiagramm
        var ctx2 = document.getElementById('trafficChart').getContext('2d');
        var trafficChart = new Chart(ctx2, {
            type: 'doughnut',
            data: {
                labels: ['HTTP (80)', 'HTTPS (443)', 'Andere'],
                datasets: [{
                    data: [15, 65, 20],
                    backgroundColor: ['#4e73df', '#1cc88a', '#36b9cc'],
                    hoverBackgroundColor: ['#2e59d9', '#17a673', '#2c9faf'],
                    hoverBorderColor: 'rgba(234, 236, 244, 1)',
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false,
                    },
                },
                cutout: '80%',
            },
        });
    </script>
    </body>
    </html>
    """
    
    return render_template_string(template, **data)

if __name__ == '__main__':
    # Überprüfe erforderliche Abhängigkeiten
    try:
        import psutil
    except ImportError:
        print("Installiere erforderliche Abhängigkeiten...")
        os.system('pip install psutil')
        print("Bitte starten Sie das Skript erneut.")
        sys.exit(1)
    
    print("\n=== NETZWERK-SICHERHEITS-ÜBERWACHUNG ===")
    print(f"Lokaler Zugriff:  http://127.0.0.1:{PORT}")
    print(f"Netzwerkzugriff: http://{IP_ADDRESS}:{PORT}")
    print("Drücken Sie Strg+C zum Beenden")
    print("=" * 50 + "\n")
    
    try:
        app.run(host='0.0.0.0', port=PORT, debug=True)
    except Exception as e:
        print(f"Fehler beim Starten des Servers: {e}")
        print("Mögliche Ursachen:")
        print("1. Ein anderer Dienst verwendet bereits den Port", PORT)
        print("2. Keine Berechtigung, den Port zu öffnen")
        print("3. Firewall blockiert den Zugriff")
        sys.exit(1)
