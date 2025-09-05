# 📄 admin_dashboard_api.py - Das Zentrale Kommando-Center

## 🎯 **Was ist diese Datei?**

`admin_dashboard_api.py` ist das **zentrale Kommando-Center** des NetzDefender AI Systems. Es überwacht alle Server, sammelt Metriken und bietet eine Web-Oberfläche für Administratoren.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Multi-Server Überwachung**
```python
self.servers = {
    "live": {
        "name": "Live Server",
        "host": config.get("live_server_host", "live.netzdefender-ai.com"),
        "port": config.get("live_server_port", 5001),
        "api_key": config.get("live_api_key", ""),
        "status": "unknown",
        "last_check": None
    },
    "training": {
        "name": "Training Server", 
        "host": config.get("training_server_host", "training.netzdefender-ai.com"),
        "port": config.get("training_server_port", 5002),
        "api_key": config.get("training_api_key", ""),
        "status": "unknown",
        "last_check": None
    }
}
```

**Was passiert hier:**
- Alle Server werden in einem Dictionary definiert
- Jeder Server hat Host, Port, API-Key und Status
- Konfiguration wird aus Config-Datei geladen
- Status wird kontinuierlich überwacht

**Warum diese Struktur:**
- **Skalierbar**: Einfach neue Server hinzufügen
- **Konfigurierbar**: Alle Einstellungen zentral
- **Überwachbar**: Status jedes Servers verfolgbar
- **Sicher**: API-Keys für authentifizierte Kommunikation

### 2. **Dashboard-Datenbank für Metriken**
```python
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
            timestamp TEXT
        )
    ''')
    
    # Tabelle für Alerts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT,
            severity TEXT,
            message TEXT,
            server_name TEXT,
            timestamp TEXT,
            acknowledged BOOLEAN DEFAULT 0
        )
    ''')
```

**Was passiert hier:**
- SQLite-Datenbank wird initialisiert
- Tabellen für Server-Status und Alerts werden erstellt
- Historische Daten werden gespeichert
- Alerts können bestätigt werden

**Warum eine Datenbank:**
- **Persistenz**: Daten überleben Server-Neustarts
- **Historie**: Trends und Entwicklungen erkennbar
- **Abfragen**: SQL für komplexe Analysen
- **Reporting**: Basis für Berichte und Dashboards

### 3. **Kontinuierliches Server-Monitoring**
```python
def _monitor_servers(self):
    """Kontinuierliches Server-Monitoring."""
    while self.monitoring_active:
        try:
            for server_id, server_info in self.servers.items():
                # Server-Status prüfen
                status = self._check_server_status(server_id)
                
                # Performance-Metriken sammeln
                metrics = self._collect_server_metrics(server_id)
                
                # In Datenbank speichern
                self._save_server_status(server_id, status, metrics)
                
                # Alerts prüfen
                self._check_for_alerts(server_id, status, metrics)
            
            # Dashboard-Statistiken aktualisieren
            self._update_dashboard_stats()
            
            time.sleep(30)  # Alle 30 Sekunden prüfen
            
        except Exception as e:
            print(f"[MONITORING] Fehler: {e}")
            time.sleep(60)  # Bei Fehlern länger warten
```

**Was passiert hier:**
- Endlos-Schleife überwacht alle Server
- Status und Metriken werden alle 30 Sekunden gesammelt
- Daten werden in Datenbank gespeichert
- Automatische Alert-Generierung bei Problemen

**Warum kontinuierliches Monitoring:**
- **Früherkennung**: Probleme werden sofort erkannt
- **Proaktiv**: Handeln bevor Ausfälle auftreten
- **Metriken**: Performance-Trends verfolgen
- **SLA-Monitoring**: Service Level Agreements überwachen

### 4. **REST API für Dashboard-Frontend**
```python
@self.app.route('/api/servers', methods=['GET'])
def get_servers():
    """Gibt Status aller Server zurück."""
    try:
        server_data = {}
        for server_id, server_info in self.servers.items():
            # Aktuelle Metriken aus Datenbank holen
            metrics = self._get_latest_metrics(server_id)
            
            server_data[server_id] = {
                "name": server_info["name"],
                "status": server_info["status"],
                "last_check": server_info["last_check"],
                "metrics": metrics
            }
        
        return jsonify({
            "success": True,
            "servers": server_data,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
```

**Was passiert hier:**
- REST API-Endpunkt für Server-Status
- Aktuelle Metriken werden aus Datenbank geholt
- JSON-Response für Frontend
- Fehlerbehandlung mit HTTP-Status-Codes

**Warum REST API:**
- **Frontend-Backend Trennung**: Saubere Architektur
- **Wiederverwendbar**: Andere Apps können API nutzen
- **Skalierbar**: Frontend und Backend unabhängig skalierbar
- **Testbar**: API-Endpunkte einfach zu testen

### 5. **Alert-Management System**
```python
def _check_for_alerts(self, server_id, status, metrics):
    """Prüft Bedingungen für Alerts."""
    alerts = []
    
    # Server offline
    if status != "online":
        alerts.append({
            "type": "server_offline",
            "severity": "critical",
            "message": f"Server {server_id} ist offline",
            "server": server_id
        })
    
    # Hohe CPU-Auslastung
    if metrics.get("cpu_usage", 0) > 80:
        alerts.append({
            "type": "high_cpu",
            "severity": "warning", 
            "message": f"Hohe CPU-Auslastung auf {server_id}: {metrics['cpu_usage']:.1f}%",
            "server": server_id
        })
    
    # Hohe Speicher-Auslastung
    if metrics.get("memory_usage", 0) > 85:
        alerts.append({
            "type": "high_memory",
            "severity": "warning",
            "message": f"Hohe Speicher-Auslastung auf {server_id}: {metrics['memory_usage']:.1f}%",
            "server": server_id
        })
    
    # Alerts speichern
    for alert in alerts:
        self._create_alert(alert)
```

**Was passiert hier:**
- Verschiedene Alert-Bedingungen werden geprüft
- Schweregrade werden zugeordnet (critical, warning, info)
- Alerts werden in Datenbank gespeichert
- Automatische Benachrichtigungen werden ausgelöst

**Warum Alert-System:**
- **Proaktiv**: Probleme werden sofort gemeldet
- **Priorisierung**: Schweregrade helfen bei Triage
- **Nachverfolgung**: Alle Alerts werden protokolliert
- **Automatisierung**: Keine manuelle Überwachung nötig

### 6. **Web-Dashboard Interface**
```python
@self.app.route('/admin')
def admin_dashboard():
    """Hauptseite des Admin-Dashboards."""
    return render_template('admin_dashboard.html')

@self.app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Gibt Dashboard-Statistiken zurück."""
    try:
        # Aktuelle Statistiken sammeln
        stats = {
            "servers_online": sum(1 for s in self.servers.values() if s["status"] == "online"),
            "total_servers": len(self.servers),
            "active_alerts": self._count_active_alerts(),
            "system_health": self._calculate_system_health(),
            "uptime": self._calculate_uptime(),
            "last_update": datetime.now().isoformat()
        }
        
        return jsonify({
            "success": True,
            "stats": stats
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
```

**Was passiert hier:**
- HTML-Template für Dashboard wird bereitgestellt
- API-Endpunkt für Dashboard-Statistiken
- Verschiedene Metriken werden berechnet
- Real-time Updates für Frontend

**Warum Web-Interface:**
- **Benutzerfreundlich**: Grafische Oberfläche statt Kommandozeile
- **Zugänglich**: Von überall per Browser erreichbar
- **Real-time**: Live-Updates der Daten
- **Responsive**: Funktioniert auf Desktop und Mobile

### 7. **Server-Management Funktionen**
```python
@self.app.route('/api/servers/<server_id>/restart', methods=['POST'])
def restart_server(server_id):
    """Startet einen Server neu."""
    if server_id not in self.servers:
        return jsonify({"error": "Server nicht gefunden"}), 404
    
    try:
        server_info = self.servers[server_id]
        
        # Restart-Befehl an Server senden
        response = requests.post(
            f"http://{server_info['host']}:{server_info['port']}/api/restart",
            headers={"Authorization": f"Bearer {server_info['api_key']}"},
            timeout=30
        )
        
        if response.status_code == 200:
            # Alert erstellen
            self._create_alert({
                "type": "server_restart",
                "severity": "info",
                "message": f"Server {server_id} wurde neu gestartet",
                "server": server_id
            })
            
            return jsonify({
                "success": True,
                "message": f"Server {server_id} wird neu gestartet"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Restart-Befehl fehlgeschlagen"
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
```

**Was passiert hier:**
- API-Endpunkt zum Neustarten von Servern
- HTTP-Request an Ziel-Server
- Authentifizierung mit API-Key
- Alert-Erstellung für Dokumentation

**Warum Remote-Management:**
- **Zentral**: Alle Server von einem Ort verwalten
- **Effizient**: Kein manueller Zugang zu jedem Server nötig
- **Protokolliert**: Alle Aktionen werden dokumentiert
- **Sicher**: Authentifizierte API-Aufrufe

## ❓ **Warum ist diese Architektur so komplex?**

### **Enterprise-Anforderungen:**
1. **Skalierbarkeit**: Hunderte von Servern überwachen
2. **Verfügbarkeit**: 24/7 Betrieb ohne Ausfälle
3. **Observability**: Vollständige Transparenz über System-Status
4. **Automation**: Minimale manuelle Eingriffe

### **Monitoring-Best-Practices:**
1. **Proactive Monitoring**: Probleme vor Ausfällen erkennen
2. **Centralized Logging**: Alle Logs an einem Ort
3. **Alert Management**: Intelligente Benachrichtigungen
4. **Historical Data**: Trends und Kapazitätsplanung

## 🔗 **Verbindungen zu anderen Dateien:**

### **Überwacht diese Server:**
- `live_server_enhanced.py` → Produktions-KI-Server
- `training_server_enhanced.py` → Training-Server
- `model_sync_manager.py` → Synchronisations-Manager

### **Nutzt diese Daten:**
- Server-APIs → Status und Metriken
- `admin_dashboard.db` → Historische Daten
- `templates/admin_dashboard.html` → Web-Interface

### **Wird genutzt von:**
- Administratoren → Web-Dashboard
- Monitoring-Tools → API-Endpunkte
- Alert-Systeme → Benachrichtigungen

## 📚 **Was kannst du hier lernen?**

### **Web-Development:**
1. **Flask Framework** - Python Web-Apps entwickeln
2. **REST API Design** - Saubere API-Architektur
3. **Template Rendering** - HTML-Templates mit Daten füllen
4. **CORS Handling** - Cross-Origin Resource Sharing
5. **Error Handling** - Robuste Web-APIs

### **System-Monitoring:**
1. **Health Checks** - System-Gesundheit überwachen
2. **Metrics Collection** - Performance-Daten sammeln
3. **Alert Management** - Intelligente Benachrichtigungen
4. **Dashboard Design** - Übersichtliche Datenvisualisierung
5. **Historical Analysis** - Trend-Analyse

### **Database Design:**
1. **Schema Design** - Datenbank-Strukturen planen
2. **Time Series Data** - Zeitbasierte Metriken speichern
3. **Indexing** - Performance-Optimierung
4. **Data Retention** - Alte Daten verwalten
5. **Backup Strategies** - Datensicherung

## 🚀 **Praktische Übungen:**

### **Übung 1: Neue Metriken hinzufügen**
```python
def _collect_extended_metrics(self, server_id):
    """Sammelt erweiterte Server-Metriken."""
    try:
        server_info = self.servers[server_id]
        
        # Basis-Metriken
        metrics = self._collect_server_metrics(server_id)
        
        # Erweiterte Metriken
        response = requests.get(
            f"http://{server_info['host']}:{server_info['port']}/api/extended-metrics",
            headers={"Authorization": f"Bearer {server_info['api_key']}"},
            timeout=10
        )
        
        if response.status_code == 200:
            extended = response.json()
            metrics.update({
                "disk_usage": extended.get("disk_usage", 0),
                "network_io": extended.get("network_io", 0),
                "active_connections": extended.get("active_connections", 0),
                "response_time_avg": extended.get("response_time_avg", 0)
            })
        
        return metrics
        
    except Exception as e:
        print(f"[METRICS] Fehler beim Sammeln erweiterter Metriken: {e}")
        return self._collect_server_metrics(server_id)
```

### **Übung 2: Custom Alert-Regeln**
```python
def _check_custom_alerts(self, server_id, metrics):
    """Prüft benutzerdefinierte Alert-Regeln."""
    alerts = []
    
    # Disk Space Alert
    if metrics.get("disk_usage", 0) > 90:
        alerts.append({
            "type": "disk_full",
            "severity": "critical",
            "message": f"Festplatte fast voll auf {server_id}: {metrics['disk_usage']:.1f}%",
            "server": server_id
        })
    
    # Response Time Alert
    if metrics.get("response_time_avg", 0) > 2000:  # 2 Sekunden
        alerts.append({
            "type": "slow_response",
            "severity": "warning",
            "message": f"Langsame Antwortzeiten auf {server_id}: {metrics['response_time_avg']:.0f}ms",
            "server": server_id
        })
    
    # Connection Limit Alert
    if metrics.get("active_connections", 0) > 1000:
        alerts.append({
            "type": "connection_limit",
            "severity": "warning",
            "message": f"Viele aktive Verbindungen auf {server_id}: {metrics['active_connections']}",
            "server": server_id
        })
    
    for alert in alerts:
        self._create_alert(alert)
```

### **Übung 3: Dashboard-Widget für Trends**
```python
@self.app.route('/api/dashboard/trends', methods=['GET'])
def get_trends():
    """Gibt Trend-Daten für Dashboard zurück."""
    try:
        hours = int(request.args.get('hours', 24))
        
        conn = sqlite3.connect(self.dashboard_db)
        cursor = conn.cursor()
        
        # CPU-Trend der letzten X Stunden
        cursor.execute('''
            SELECT server_name, 
                   strftime('%H', timestamp) as hour,
                   AVG(cpu_usage) as avg_cpu
            FROM server_status 
            WHERE timestamp > datetime('now', '-{} hours')
            GROUP BY server_name, hour
            ORDER BY server_name, hour
        '''.format(hours))
        
        cpu_trends = {}
        for row in cursor.fetchall():
            server, hour, avg_cpu = row
            if server not in cpu_trends:
                cpu_trends[server] = []
            cpu_trends[server].append({
                "hour": hour,
                "cpu": round(avg_cpu, 2)
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "trends": {
                "cpu": cpu_trends,
                "timeframe": f"{hours} hours"
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
```

## 🎯 **Zusammenfassung:**

`admin_dashboard_api.py` ist das **Nervenzentrum** des Systems:
- **Überwacht alle Server** in Echtzeit
- **Sammelt Performance-Metriken** kontinuierlich
- **Generiert intelligente Alerts** bei Problemen
- **Bietet Web-Dashboard** für Administratoren
- **Ermöglicht Remote-Management** aller Server
- **Speichert historische Daten** für Analysen

Es ist ein perfektes Beispiel für:
- **Enterprise Monitoring** - Professionelle Überwachung
- **Web-API Development** - Moderne REST APIs
- **Real-time Dashboards** - Live-Datenvisualisierung
- **Alert Management** - Intelligente Benachrichtigungen
- **System Integration** - Alle Komponenten verbunden

**Das ist ein echtes Enterprise-Monitoring-System!** 📊
