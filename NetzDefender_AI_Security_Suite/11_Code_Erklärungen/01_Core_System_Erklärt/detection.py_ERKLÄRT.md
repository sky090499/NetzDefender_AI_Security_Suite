# 📄 detection.py - Das KI-Gehirn für Angriffserkennung

## 🎯 **Was ist diese Datei?**

`detection.py` ist das **Herzstück der KI-Angriffserkennung**. Hier werden verdächtige Aktivitäten erkannt und Angreifer automatisch blockiert.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Angriffs-Simulation (Basis-Version)**
```python
def simulate_attack_check(ip_address: str):
    """Simuliert die Erkennung eines Angriffs von einer bestimmten IP."""
    
    log_event(f"⚠️ Angriff erkannt von IP: {ip_address}")
    print(f"[SICHERHEIT] Angriff von {ip_address} erkannt – wird blockiert!")
    
    # IP zur Blacklist hinzufügen
    blacklist_ip(ip_address)
```

**Was passiert hier:**
- Eine IP-Adresse wird als "Angreifer" markiert
- Ein Log-Eintrag wird erstellt
- Die IP wird automatisch zur Blacklist hinzugefügt

**Warum "simulate":**
- **Entwicklungsphase**: Echte Angriffserkennung ist komplex
- **Testing**: Einfach zu testen ohne echte Angriffe
- **Grundlage**: Basis für echte KI-Erkennung

### 2. **Automatische IP-Blacklisting**
```python
def blacklist_ip(ip_address: str):
    """Fügt eine IP zur Blacklist-Datei hinzu, wenn sie noch nicht vorhanden ist."""
    try:
        with open(BLACKLIST_PATH, "r") as f:
            blacklisted_ips = f.read().splitlines()
    except FileNotFoundError:
        blacklisted_ips = []
```

**Was passiert hier:**
- Die Blacklist-Datei wird gelesen
- Alle bereits blockierten IPs werden geladen
- Falls die Datei nicht existiert, wird eine leere Liste erstellt

**Warum try-except:**
- **Robustheit**: Programm stürzt nicht ab, wenn Datei fehlt
- **Erste Ausführung**: Beim ersten Start gibt es noch keine Blacklist
- **Fehlerbehandlung**: Professionelle Programmierung

### 3. **Doppelte Einträge vermeiden**
```python
if ip_address not in blacklisted_ips:
    with open(BLACKLIST_PATH, "a") as f:
        f.write(ip_address + "\n")
    log_event(f"🛡️ IP zur Blacklist hinzugefügt: {ip_address}")
else:
    log_event(f"ℹ️ IP bereits auf der Blacklist: {ip_address}")
```

**Was passiert hier:**
- Prüfung, ob IP bereits blockiert ist
- Nur neue IPs werden hinzugefügt
- Entsprechende Log-Meldung wird erstellt

**Warum diese Prüfung:**
- **Effizienz**: Keine doppelten Einträge in der Datei
- **Klarheit**: Logs zeigen, was wirklich passiert ist
- **Performance**: Datei wird nicht unnötig groß

## ❓ **Warum ist der Code so einfach gehalten?**

### **Evolutionäre Entwicklung:**
1. **Phase 1** (Aktuell): Einfache Simulation
2. **Phase 2**: Echte Netzwerk-Analyse
3. **Phase 3**: Machine Learning Integration
4. **Phase 4**: Erweiterte KI-Algorithmen

### **KISS-Prinzip** (Keep It Simple, Stupid):
- **Verständlich**: Jeder kann den Code lesen
- **Wartbar**: Einfach zu erweitern und zu ändern
- **Testbar**: Funktionen sind klein und fokussiert
- **Zuverlässig**: Weniger Code = weniger Fehler

## ⚙️ **Wie würde echte KI-Erkennung aussehen?**

### **Erweiterte Version (Beispiel):**
```python
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

class AdvancedThreatDetection:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1)
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def extract_features(self, network_data):
        """Extrahiert Features aus Netzwerk-Daten."""
        features = []
        
        # Beispiel-Features:
        features.append(len(network_data.get('payload', '')))  # Paket-Größe
        features.append(network_data.get('port', 0))           # Port-Nummer
        features.append(network_data.get('frequency', 0))      # Anfrage-Häufigkeit
        features.append(network_data.get('time_pattern', 0))   # Zeit-Muster
        
        return np.array(features).reshape(1, -1)
    
    def detect_attack(self, network_data):
        """Erkennt Angriffe mit Machine Learning."""
        if not self.is_trained:
            return False, 0.0
        
        features = self.extract_features(network_data)
        features_scaled = self.scaler.transform(features)
        
        # -1 = Anomalie (Angriff), 1 = Normal
        prediction = self.model.predict(features_scaled)[0]
        confidence = self.model.decision_function(features_scaled)[0]
        
        is_attack = prediction == -1
        confidence_score = abs(confidence)
        
        return is_attack, confidence_score
```

**Was würde das bedeuten:**
- **Machine Learning**: Echte KI-Algorithmen
- **Feature Extraction**: Wichtige Merkmale aus Daten extrahieren
- **Anomalie-Erkennung**: Ungewöhnliche Muster finden
- **Confidence Score**: Wie sicher ist die Erkennung?

## 🔗 **Verbindungen zu anderen Dateien:**

### **Input (Daten kommen von):**
- `network_monitor.py` → Netzwerk-Traffic-Daten
- `database.py` → Historische Angriffsdaten
- `config/settings.py` → Erkennungs-Parameter

### **Output (Daten gehen an):**
- `blacklist.txt` → Blockierte IP-Adressen
- `alert_system.py` → Benachrichtigungen
- `database.py` → Angriffs-Logs
- `utils/logger.py` → System-Logs

### **Datenfluss:**
1. **Netzwerk-Monitor** sammelt Traffic-Daten
2. **Detection** analysiert die Daten
3. **Bei Angriff**: IP wird zur Blacklist hinzugefügt
4. **Alert-System** sendet Benachrichtigung
5. **Database** speichert den Vorfall

## 📚 **Was kannst du hier lernen?**

### **Python-Konzepte:**
1. **File I/O** - Dateien lesen und schreiben
2. **Exception Handling** - try-except für Robustheit
3. **String Operations** - Text-Verarbeitung
4. **List Operations** - Listen durchsuchen und bearbeiten
5. **Function Design** - Kleine, fokussierte Funktionen

### **Sicherheits-Konzepte:**
1. **Blacklisting** - Bekannte Bedrohungen blockieren
2. **Logging** - Sicherheitsereignisse protokollieren
3. **Automated Response** - Automatische Gegenmaßnahmen
4. **Threat Intelligence** - Bedrohungsdaten sammeln
5. **Incident Response** - Auf Angriffe reagieren

### **Software-Design:**
1. **Single Responsibility** - Eine Funktion, eine Aufgabe
2. **Error Handling** - Graceful Degradation
3. **Data Persistence** - Daten dauerhaft speichern
4. **Modularity** - Wiederverwendbare Komponenten
5. **Extensibility** - Einfach erweiterbar

## 🚀 **Praktische Übungen:**

### **Übung 1: Erweiterte Blacklist-Funktionen**
```python
def remove_from_blacklist(ip_address: str):
    """Entfernt eine IP von der Blacklist."""
    try:
        with open(BLACKLIST_PATH, "r") as f:
            lines = f.readlines()
        
        with open(BLACKLIST_PATH, "w") as f:
            for line in lines:
                if line.strip() != ip_address:
                    f.write(line)
        
        log_event(f"🔓 IP von Blacklist entfernt: {ip_address}")
    except Exception as e:
        log_event(f"❌ Fehler beim Entfernen von IP: {e}")

def is_blacklisted(ip_address: str) -> bool:
    """Prüft, ob eine IP auf der Blacklist steht."""
    try:
        with open(BLACKLIST_PATH, "r") as f:
            blacklisted_ips = f.read().splitlines()
        return ip_address in blacklisted_ips
    except FileNotFoundError:
        return False
```

### **Übung 2: Einfache Pattern-Erkennung**
```python
def detect_port_scan(ip_address: str, accessed_ports: list):
    """Erkennt Port-Scanning-Angriffe."""
    # Port-Scan = Viele verschiedene Ports in kurzer Zeit
    if len(accessed_ports) > 10:  # Mehr als 10 Ports
        log_event(f"🚨 Port-Scan erkannt von {ip_address}: {len(accessed_ports)} Ports")
        return True
    return False

def detect_brute_force(ip_address: str, failed_attempts: int):
    """Erkennt Brute-Force-Angriffe."""
    # Brute-Force = Viele fehlgeschlagene Login-Versuche
    if failed_attempts > 5:  # Mehr als 5 Fehlversuche
        log_event(f"🚨 Brute-Force erkannt von {ip_address}: {failed_attempts} Versuche")
        return True
    return False
```

### **Übung 3: Whitelist-System**
```python
WHITELIST_PATH = "whitelist.txt"

def is_whitelisted(ip_address: str) -> bool:
    """Prüft, ob eine IP auf der Whitelist steht."""
    try:
        with open(WHITELIST_PATH, "r") as f:
            whitelisted_ips = f.read().splitlines()
        return ip_address in whitelisted_ips
    except FileNotFoundError:
        return False

def smart_blacklist_ip(ip_address: str):
    """Intelligente Blacklist - prüft erst Whitelist."""
    if is_whitelisted(ip_address):
        log_event(f"✅ IP ist auf Whitelist, wird nicht blockiert: {ip_address}")
        return
    
    blacklist_ip(ip_address)
```

## 🎯 **Zusammenfassung:**

`detection.py` ist der **Sicherheits-Kern** des Systems:
- **Erkennt** verdächtige Aktivitäten
- **Blockiert** Angreifer automatisch
- **Protokolliert** alle Sicherheitsereignisse
- **Verhindert** doppelte Einträge
- **Behandelt** Fehler robust

Es ist ein perfektes Beispiel für:
- **Evolutionäre Entwicklung** - Einfach anfangen, dann erweitern
- **Defensive Programmierung** - Fehler antizipieren
- **Klare Verantwortlichkeiten** - Jede Funktion hat einen Zweck
- **Erweiterbarkeit** - Basis für komplexere KI-Systeme

**Das ist der Grundstein für jedes Sicherheitssystem!** 🛡️
