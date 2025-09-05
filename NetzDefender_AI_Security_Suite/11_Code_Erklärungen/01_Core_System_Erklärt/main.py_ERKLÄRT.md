# 📄 main.py - Das Herzstück des NetzDefender AI Systems

## 🎯 **Was ist diese Datei?**

`main.py` ist die **Hauptdatei** des gesamten NetzDefender AI Systems. Sie ist der zentrale Einstiegspunkt und koordiniert alle anderen Komponenten.

## 🔍 **Was passiert in dieser Datei?**

### 1. **System-Initialisierung**
```python
class NetzDefenderAI:
    def __init__(self):
        self.running = False
        self.components = {
            'database': db,
            'network_monitor': network_monitor,
            'alert_system': alert_system,
            'api_server': api_server,
            'companion_app': companion_server
        }
```

**Was passiert hier:**
- Eine Hauptklasse `NetzDefenderAI` wird erstellt
- Alle wichtigen Systemkomponenten werden in einem Dictionary gespeichert
- Das System wird auf "nicht laufend" gesetzt

**Warum so:**
- **Zentrale Kontrolle**: Eine Klasse kontrolliert das gesamte System
- **Modularität**: Jede Komponente ist separat und austauschbar
- **Übersichtlichkeit**: Alle Teile sind an einem Ort definiert

### 2. **Signal-Handler für sauberes Beenden**
```python
signal.signal(signal.SIGINT, self._signal_handler)
signal.signal(signal.SIGTERM, self._signal_handler)
```

**Was passiert hier:**
- Das System "hört" auf Betriebssystem-Signale (Ctrl+C, Beenden)
- Wenn ein Signal kommt, wird eine spezielle Funktion aufgerufen

**Warum wichtig:**
- **Datenschutz**: System kann sich sauber beenden
- **Keine Datenverluste**: Alle offenen Dateien werden geschlossen
- **Professionell**: Verhält sich wie echte Server-Software

### 3. **System-Start Prozess**
```python
def start(self):
    print("\n" + "="*60)
    print("[NETZDEFENDER AI] INTELLIGENTES SICHERHEITSSYSTEM")
    print("[CEDRIC LAUTERBACH] Entwickelt 2025")
    print("="*60)
```

**Was passiert hier:**
- Ein schönes Banner wird angezeigt
- Konfigurationsinformationen werden ausgegeben
- Alle Komponenten werden nacheinander gestartet

**Warum so gestaltet:**
- **Benutzerfreundlichkeit**: Nutzer sehen sofort, was läuft
- **Debugging**: Konfiguration ist sofort sichtbar
- **Professionalität**: Sieht aus wie echte Enterprise-Software

### 4. **Komponenten-Management**
```python
def _start_components(self):
    """Startet alle Systemkomponenten in der richtigen Reihenfolge."""
    startup_order = [
        ('database', 'Datenbank-System'),
        ('network_monitor', 'Netzwerk-Monitor'),
        ('alert_system', 'Benachrichtigungs-System'),
        ('api_server', 'REST API Server'),
        ('companion_app', 'Companion App Server')
    ]
```

**Was passiert hier:**
- Komponenten werden in einer bestimmten Reihenfolge gestartet
- Jede Komponente wird einzeln initialisiert
- Bei Fehlern wird das System sauber beendet

**Warum diese Reihenfolge:**
1. **Datenbank zuerst** - Alle anderen brauchen Daten
2. **Netzwerk-Monitor** - Überwacht das Netzwerk
3. **Alert-System** - Kann Warnungen senden
4. **API-Server** - Externe Schnittstelle
5. **Companion App** - Benutzeroberfläche

### 5. **Haupt-Loop (Endlos-Schleife)**
```python
def _main_loop(self):
    """Hauptschleife des Systems."""
    log_event("system", "INFO", "Hauptschleife gestartet")
    
    while self.running:
        try:
            # System-Status prüfen
            self._check_system_health()
            
            # Kurz warten, um CPU zu schonen
            time.sleep(1)
            
        except Exception as e:
            log_event("system", "ERROR", f"Fehler in Hauptschleife: {e}")
            time.sleep(5)  # Bei Fehlern länger warten
```

**Was passiert hier:**
- Das System läuft in einer Endlos-Schleife
- Jede Sekunde wird der System-Status geprüft
- Bei Fehlern wird gewartet und weitergemacht

**Warum eine Endlos-Schleife:**
- **Kontinuierlicher Betrieb**: System läuft 24/7
- **Überwachung**: Regelmäßige Gesundheitsprüfung
- **Fehlerbehandlung**: System stürzt nicht bei einem Fehler ab

## ❓ **Warum ist der Code so aufgebaut?**

### **Design-Prinzipien:**

#### 1. **Single Responsibility Principle**
- Jede Klasse hat nur eine Aufgabe
- `NetzDefenderAI` koordiniert nur, macht aber nicht die eigentliche Arbeit

#### 2. **Dependency Injection**
- Komponenten werden von außen "eingespritzt"
- Macht das System testbar und flexibel

#### 3. **Graceful Shutdown**
- System kann sauber beendet werden
- Keine Datenverluste oder hängende Prozesse

#### 4. **Error Handling**
- Jeder kritische Bereich ist in try-catch eingepackt
- System ist robust gegen Fehler

## ⚙️ **Wie funktioniert es technisch?**

### **Threading (Parallel-Verarbeitung):**
```python
# Jede Komponente läuft in einem eigenen Thread
api_thread = threading.Thread(target=api_server.start, daemon=True)
api_thread.start()
```

**Was bedeutet das:**
- **Parallel**: Mehrere Dinge laufen gleichzeitig
- **Daemon**: Thread stirbt mit dem Hauptprogramm
- **Non-blocking**: Hauptprogramm wartet nicht

### **Signal-Handling:**
```python
def _signal_handler(self, signum, frame):
    print(f"\n[SYSTEM] Signal {signum} empfangen. Beende System...")
    self.stop()
```

**Was bedeutet das:**
- **Signum**: Nummer des empfangenen Signals
- **Frame**: Aktueller Ausführungskontext (nicht wichtig für uns)
- **Graceful**: System beendet sich kontrolliert

### **Logging:**
```python
from utils.logger import log_event
log_event("system", "INFO", "System gestartet")
```

**Was bedeutet das:**
- **Strukturiertes Logging**: Kategorie, Level, Nachricht
- **Nachverfolgbar**: Alle Ereignisse werden aufgezeichnet
- **Debugging**: Bei Problemen kann man die Logs analysieren

## 🔗 **Verbindungen zu anderen Dateien:**

### **Importierte Module:**
- `config/settings.py` → Konfiguration
- `core/database.py` → Datenbank-Verwaltung
- `core/network_monitor.py` → Netzwerk-Überwachung
- `core/alert_system.py` → Benachrichtigungen
- `api/security_api.py` → REST API
- `app_interface/app_api.py` → Benutzeroberfläche
- `utils/logger.py` → Logging-System

### **Datenfluss:**
1. **main.py** startet alle Komponenten
2. **network_monitor** erkennt Angriffe
3. **database** speichert Ereignisse
4. **alert_system** sendet Benachrichtigungen
5. **api_server** stellt Daten für externe Systeme bereit
6. **companion_app** zeigt Daten in der Benutzeroberfläche

## 📚 **Was kannst du hier lernen?**

### **Python-Konzepte:**
1. **Klassen und Objekte** - Objektorientierte Programmierung
2. **Threading** - Parallele Verarbeitung
3. **Signal Handling** - System-Integration
4. **Exception Handling** - Fehlerbehandlung
5. **Import-System** - Modulare Programmierung

### **Software-Design:**
1. **MVC-Pattern** - Model-View-Controller Trennung
2. **Dependency Injection** - Lose Kopplung
3. **Observer Pattern** - Event-basierte Architektur
4. **Singleton Pattern** - Einmal-Instanziierung
5. **Factory Pattern** - Objekt-Erstellung

### **System-Programmierung:**
1. **Daemon-Prozesse** - Hintergrund-Services
2. **Process Management** - Prozess-Kontrolle
3. **Resource Management** - Speicher und CPU
4. **Logging** - Systemüberwachung
5. **Configuration Management** - Einstellungen

## 🚀 **Praktische Übungen:**

### **Übung 1: Neue Komponente hinzufügen**
```python
# In __init__ hinzufügen:
'new_component': new_component_instance

# In _start_components hinzufügen:
('new_component', 'Meine neue Komponente')
```

### **Übung 2: Eigenes Logging hinzufügen**
```python
# Eigene Log-Nachrichten:
log_event("mein_modul", "INFO", "Meine Nachricht")
log_event("mein_modul", "ERROR", "Ein Fehler ist aufgetreten")
```

### **Übung 3: Konfiguration erweitern**
```python
# Neue Konfigurationswerte nutzen:
if CONFIG.get('meine_option', False):
    print("Meine Option ist aktiviert!")
```

## 🎯 **Zusammenfassung:**

`main.py` ist das **Gehirn** des Systems:
- **Koordiniert** alle anderen Komponenten
- **Startet** das System in der richtigen Reihenfolge
- **Überwacht** die Systemgesundheit
- **Behandelt** Fehler robust
- **Beendet** sich sauber

Es ist ein perfektes Beispiel für **professionelle Python-Programmierung** mit allen wichtigen Konzepten wie Threading, Error Handling, Logging und sauberer Architektur.

**Das ist der Grundstein für jede größere Python-Anwendung!** 🏗️
