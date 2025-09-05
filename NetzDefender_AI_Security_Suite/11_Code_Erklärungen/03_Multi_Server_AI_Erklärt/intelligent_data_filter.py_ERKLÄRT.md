# 📄 intelligent_data_filter.py - Der KI-Datenqualitäts-Experte

## 🎯 **Was ist diese Datei?**

`intelligent_data_filter.py` ist der **intelligente Datenfilter** des NetzDefender AI Systems. Er entscheidet automatisch, welche Daten gut genug für das KI-Training sind und filtert schlechte, irrelevante oder falsche Daten heraus.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Intelligente Datenqualitäts-Bewertung**
```python
class IntelligentDataFilter:
    def __init__(self, config):
        self.config = config
        self.filter_db = "data_filter.db"
        self.learning_threshold = config.get('learning_threshold', 0.7)
        self.false_positive_threshold = config.get('false_positive_threshold', 0.3)
        
        # Datenqualitäts-Metriken
        self.data_quality_scores = {}
        self.ip_reputation_cache = {}
        self.pattern_frequency = defaultdict(int)
        self.false_positive_patterns = set()
```

**Was passiert hier:**
- Schwellenwerte für Datenqualität werden gesetzt
- Cache für IP-Reputation wird initialisiert
- Muster-Häufigkeiten werden getrackt
- Bekannte False-Positive Muster werden gespeichert

**Warum diese Struktur:**
- **Qualitätskontrolle**: Nur gute Daten für KI-Training verwenden
- **Performance**: Caching für schnelle Bewertungen
- **Lernfähig**: System merkt sich schlechte Muster
- **Konfigurierbar**: Schwellenwerte anpassbar

### 2. **Datenbank für Qualitäts-Tracking**
```python
def _init_filter_database(self):
    """Initialisiert Filter-Datenbank."""
    conn = sqlite3.connect(self.filter_db)
    cursor = conn.cursor()
    
    # Tabelle für Datenqualität
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS data_quality (
            data_hash TEXT PRIMARY KEY,
            source_ip TEXT,
            attack_type TEXT,
            confidence_score REAL,
            quality_score REAL,
            is_valid BOOLEAN,
            timestamp TEXT,
            features TEXT
        )
    ''')
    
    # Tabelle für IP-Reputation
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ip_reputation (
            ip_address TEXT PRIMARY KEY,
            reputation_score REAL,
            attack_count INTEGER,
            false_positive_count INTEGER,
            last_seen TEXT,
            is_whitelisted BOOLEAN DEFAULT 0
        )
    ''')
```

**Was passiert hier:**
- SQLite-Datenbank für Qualitätsdaten wird erstellt
- Jeder Datensatz bekommt einen eindeutigen Hash
- IP-Reputation wird separat getrackt
- Whitelist-Funktionalität ist integriert

**Warum diese Datenbank-Struktur:**
- **Eindeutigkeit**: Keine doppelten Bewertungen
- **Nachverfolgbarkeit**: Vollständige Historie aller Entscheidungen
- **IP-Intelligence**: Reputation von IP-Adressen lernen
- **Performance**: Schnelle Abfragen durch Indizierung

### 3. **Hauptfilter-Logik**
```python
def filter_data(self, raw_data):
    """Hauptfunktion zur Datenfilterung."""
    try:
        # Basis-Validierung
        if not self._basic_validation(raw_data):
            self.filter_stats["rejected"] += 1
            return {
                "use_for_training": False,
                "quality_score": 0.0,
                "reason": "Basis-Validierung fehlgeschlagen"
            }
        
        # Duplikat-Check
        data_hash = self._calculate_data_hash(raw_data)
        if self._is_duplicate(data_hash):
            self.filter_stats["duplicates"] += 1
            return {
                "use_for_training": False,
                "quality_score": 0.0,
                "reason": "Duplikat erkannt"
            }
        
        # Qualitäts-Score berechnen
        quality_score = self._calculate_quality_score(raw_data)
        
        # False-Positive Check
        is_false_positive = self._detect_false_positive(raw_data)
        
        # Finale Entscheidung
        use_for_training = (
            quality_score >= self.learning_threshold and
            not is_false_positive
        )
        
        # Statistiken updaten
        self.filter_stats["total_processed"] += 1
        if use_for_training:
            self.filter_stats["accepted"] += 1
        else:
            self.filter_stats["rejected"] += 1
            if is_false_positive:
                self.filter_stats["false_positives"] += 1
            if quality_score < self.learning_threshold:
                self.filter_stats["low_quality"] += 1
        
        # Ergebnis in Datenbank speichern
        self._save_filter_result(data_hash, raw_data, quality_score, use_for_training)
        
        return {
            "use_for_training": use_for_training,
            "quality_score": quality_score,
            "is_false_positive": is_false_positive,
            "data_hash": data_hash,
            "features": self._extract_features(raw_data)
        }
        
    except Exception as e:
        print(f"[FILTER] Fehler bei Datenfilterung: {e}")
        return {
            "use_for_training": False,
            "quality_score": 0.0,
            "reason": f"Fehler: {str(e)}"
        }
```

**Was passiert hier:**
- Mehrstufiger Filterprozess wird durchgeführt
- Basis-Validierung, Duplikat-Check, Qualitätsbewertung
- False-Positive Erkennung
- Finale Entscheidung basierend auf Schwellenwerten
- Alle Ergebnisse werden in Datenbank gespeichert

**Warum so komplex:**
- **Mehrstufig**: Verschiedene Aspekte der Datenqualität prüfen
- **Nachvollziehbar**: Jede Entscheidung wird begründet
- **Lernfähig**: System verbessert sich durch Feedback
- **Robust**: Fehlerbehandlung für alle Schritte

### 4. **Qualitäts-Score Berechnung**
```python
def _calculate_quality_score(self, data):
    """Berechnet Qualitäts-Score für Daten."""
    score = 0.0
    max_score = 1.0
    
    # IP-Reputation (30% des Scores)
    ip_score = self._get_ip_reputation_score(data.get('source_ip', ''))
    score += ip_score * 0.3
    
    # Payload-Qualität (25% des Scores)
    payload_score = self._analyze_payload_quality(data.get('payload', ''))
    score += payload_score * 0.25
    
    # Pattern-Validität (20% des Scores)
    pattern_score = self._validate_attack_patterns(data)
    score += pattern_score * 0.2
    
    # Daten-Vollständigkeit (15% des Scores)
    completeness_score = self._check_data_completeness(data)
    score += completeness_score * 0.15
    
    # Konsistenz (10% des Scores)
    consistency_score = self._check_data_consistency(data)
    score += consistency_score * 0.1
    
    return min(score, max_score)
```

**Was passiert hier:**
- Gewichteter Score aus verschiedenen Faktoren
- IP-Reputation hat höchstes Gewicht (30%)
- Payload-Qualität ist zweitwichtigster Faktor
- Vollständigkeit und Konsistenz werden geprüft

**Warum diese Gewichtung:**
- **IP-Reputation**: Bekannte Angreifer vs. False Positives
- **Payload-Analyse**: Echte Angriffsmuster vs. Rauschen
- **Vollständigkeit**: Unvollständige Daten sind nutzlos
- **Konsistenz**: Widersprüchliche Daten sind schädlich

### 5. **False-Positive Erkennung**
```python
def _detect_false_positive(self, data):
    """Erkennt potenzielle False Positives."""
    false_positive_indicators = 0
    
    # Bekannte False-Positive Patterns
    payload = data.get('payload', '').lower()
    for pattern in self.false_positive_patterns:
        if pattern in payload:
            false_positive_indicators += 1
    
    # Verdächtige IP-Adressen (interne IPs, bekannte Scanner)
    source_ip = data.get('source_ip', '')
    if self._is_internal_ip(source_ip) or self._is_known_scanner(source_ip):
        false_positive_indicators += 1
    
    # Ungewöhnliche Zeitmuster (z.B. nur nachts)
    timestamp = data.get('timestamp', '')
    if self._has_suspicious_timing(timestamp):
        false_positive_indicators += 1
    
    # Payload-Anomalien (zu kurz, zu lang, nur ASCII)
    if self._has_payload_anomalies(payload):
        false_positive_indicators += 1
    
    # Schwellenwert für False-Positive
    return false_positive_indicators >= 2
```

**Was passiert hier:**
- Verschiedene Indikatoren für False Positives werden geprüft
- Bekannte schlechte Muster werden erkannt
- IP-Adressen werden auf Verdächtigkeit geprüft
- Zeit- und Payload-Anomalien werden erkannt

**Warum False-Positive Erkennung:**
- **Datenqualität**: Schlechte Daten verschlechtern KI-Modelle
- **Effizienz**: Keine Zeit mit nutzlosen Daten verschwenden
- **Genauigkeit**: Nur echte Angriffe lernen
- **Automatisierung**: Manuelles Filtern wäre zu aufwendig

### 6. **IP-Reputation System**
```python
def _get_ip_reputation_score(self, ip_address):
    """Berechnet Reputation-Score für IP-Adresse."""
    if not ip_address:
        return 0.0
    
    # Cache prüfen
    if ip_address in self.ip_reputation_cache:
        cached_data = self.ip_reputation_cache[ip_address]
        # Cache-Alter prüfen (max. 1 Stunde)
        if (datetime.now() - cached_data['timestamp']).seconds < 3600:
            return cached_data['score']
    
    # Reputation aus Datenbank laden
    conn = sqlite3.connect(self.filter_db)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT reputation_score, attack_count, false_positive_count 
        FROM ip_reputation 
        WHERE ip_address = ?
    ''', (ip_address,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        reputation_score, attack_count, fp_count = result
        
        # Score basierend auf Historie berechnen
        total_events = attack_count + fp_count
        if total_events > 0:
            # Mehr echte Angriffe = höhere Reputation
            score = attack_count / total_events
        else:
            score = 0.5  # Neutral für unbekannte IPs
    else:
        # Neue IP - neutrale Bewertung
        score = 0.5
    
    # In Cache speichern
    self.ip_reputation_cache[ip_address] = {
        'score': score,
        'timestamp': datetime.now()
    }
    
    return score
```

**Was passiert hier:**
- IP-Reputation wird aus Datenbank geladen
- Cache wird für Performance genutzt
- Score basiert auf Historie von echten vs. falschen Angriffen
- Neue IPs bekommen neutrale Bewertung

**Warum IP-Reputation:**
- **Lerneffekt**: System merkt sich gute und schlechte IPs
- **Performance**: Bekannte schlechte IPs schnell aussortieren
- **Genauigkeit**: Historische Daten verbessern Entscheidungen
- **Adaptiv**: Reputation ändert sich mit neuen Daten

### 7. **Payload-Analyse**
```python
def _analyze_payload_quality(self, payload):
    """Analysiert Qualität des Payloads."""
    if not payload:
        return 0.0
    
    quality_score = 0.0
    
    # Längen-Check
    if 10 <= len(payload) <= 10000:  # Sinnvolle Länge
        quality_score += 0.2
    
    # Entropie-Check (Randomness)
    entropy = self._calculate_entropy(payload)
    if 2.0 <= entropy <= 6.0:  # Nicht zu random, nicht zu uniform
        quality_score += 0.2
    
    # Angriffs-Pattern Check
    attack_patterns = [
        r'<script.*?>.*?</script>',  # XSS
        r'union.*select',           # SQL Injection
        r'\.\./',                   # Directory Traversal
        r'cmd\.exe|/bin/sh',        # Command Injection
        r'eval\s*\(',               # Code Injection
    ]
    
    pattern_matches = 0
    for pattern in attack_patterns:
        if re.search(pattern, payload, re.IGNORECASE):
            pattern_matches += 1
    
    if pattern_matches > 0:
        quality_score += min(pattern_matches * 0.15, 0.3)
    
    # Zeichen-Diversität
    unique_chars = len(set(payload.lower()))
    char_diversity = unique_chars / len(payload) if len(payload) > 0 else 0
    if 0.1 <= char_diversity <= 0.8:
        quality_score += 0.2
    
    # Struktur-Check (HTML, JSON, etc.)
    if self._has_valid_structure(payload):
        quality_score += 0.1
    
    return min(quality_score, 1.0)
```

**Was passiert hier:**
- Payload-Länge wird auf Plausibilität geprüft
- Entropie (Randomness) wird berechnet
- Bekannte Angriffsmuster werden gesucht
- Zeichen-Diversität wird analysiert
- Struktur-Validität wird geprüft

**Warum Payload-Analyse:**
- **Angriffserkennung**: Echte Angriffe haben charakteristische Muster
- **Qualitätskontrolle**: Zu kurze/lange Payloads sind oft nutzlos
- **Entropie**: Zu random = verschlüsselt, zu uniform = langweilig
- **Struktur**: Valide Struktur deutet auf echte Requests hin

### 8. **Automatische Parameter-Optimierung**
```python
def optimize_parameters(self):
    """Optimiert Filter-Parameter basierend auf Feedback."""
    try:
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        # Performance der letzten 1000 Entscheidungen analysieren
        cursor.execute('''
            SELECT quality_score, is_valid 
            FROM data_quality 
            ORDER BY timestamp DESC 
            LIMIT 1000
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        if len(results) < 100:
            return  # Nicht genug Daten für Optimierung
        
        # Aktuelle Performance berechnen
        correct_decisions = 0
        total_decisions = len(results)
        
        for quality_score, is_valid in results:
            # Entscheidung war korrekt wenn:
            # - Hoher Score + Valid = Richtig akzeptiert
            # - Niedriger Score + Invalid = Richtig abgelehnt
            predicted_valid = quality_score >= self.learning_threshold
            if predicted_valid == bool(is_valid):
                correct_decisions += 1
        
        current_accuracy = correct_decisions / total_decisions
        print(f"[OPTIMIZATION] Aktuelle Genauigkeit: {current_accuracy:.3f}")
        
        # Parameter-Anpassung
        if current_accuracy < 0.8:
            # Zu viele Fehler - Threshold erhöhen
            self.learning_threshold = min(self.learning_threshold + 0.05, 0.95)
            print(f"[OPTIMIZATION] Learning Threshold erhöht auf {self.learning_threshold:.2f}")
            
        elif current_accuracy > 0.95:
            # Sehr gut - Threshold senken für mehr Daten
            self.learning_threshold = max(self.learning_threshold - 0.02, 0.5)
            print(f"[OPTIMIZATION] Learning Threshold gesenkt auf {self.learning_threshold:.2f}")
        
        # False-Positive Threshold anpassen
        false_positive_rate = self._calculate_false_positive_rate()
        if false_positive_rate > 0.1:  # Mehr als 10% FP
            self.false_positive_threshold = max(self.false_positive_threshold - 0.05, 0.1)
            print(f"[OPTIMIZATION] FP Threshold gesenkt auf {self.false_positive_threshold:.2f}")
            
    except Exception as e:
        print(f"[OPTIMIZATION] Fehler bei Parameter-Optimierung: {e}")
```

**Was passiert hier:**
- Performance der letzten Entscheidungen wird analysiert
- Genauigkeit wird berechnet
- Schwellenwerte werden automatisch angepasst
- False-Positive Rate wird optimiert

**Warum automatische Optimierung:**
- **Selbstverbesserung**: System wird automatisch besser
- **Adaptiv**: Passt sich an neue Datentypen an
- **Effizienz**: Keine manuelle Parameter-Tuning nötig
- **Performance**: Kontinuierliche Verbesserung der Filterqualität

## ❓ **Warum ist der Datenfilter so wichtig?**

### **Machine Learning Prinzip:**
**"Garbage In, Garbage Out"** - Schlechte Daten ergeben schlechte KI-Modelle

### **Datenqualitäts-Probleme:**
1. **False Positives**: Normale Aktivität als Angriff klassifiziert
2. **Noise**: Irrelevante oder zufällige Daten
3. **Duplicates**: Gleiche Daten mehrfach
4. **Incomplete**: Unvollständige Datensätze
5. **Inconsistent**: Widersprüchliche Informationen

### **Auswirkungen schlechter Daten:**
- **Overfitting**: Modell lernt Rauschen statt Muster
- **Poor Generalization**: Funktioniert nur auf Trainingsdaten
- **False Positives**: Zu viele Fehlalarme
- **Missed Attacks**: Echte Angriffe werden übersehen

## 🔗 **Verbindungen zu anderen Dateien:**

### **Input (Daten kommen von):**
- `live_server_enhanced.py` → Echte Netzwerk-Daten
- `training_server_enhanced.py` → Rohe Trainingsdaten
- Externe Systeme → API-Aufrufe mit neuen Daten

### **Output (Daten gehen an):**
- `training_server_enhanced.py` → Gefilterte, hochwertige Trainingsdaten
- `data_filter.db` → Alle Bewertungen und Entscheidungen
- `admin_dashboard_api.py` → Filter-Statistiken

### **Datenfluss:**
1. **Rohe Daten** kommen von verschiedenen Quellen
2. **Intelligent Filter** bewertet Datenqualität
3. **Nur gute Daten** gehen an Training Server
4. **Schlechte Daten** werden abgelehnt und protokolliert
5. **System lernt** aus Feedback und optimiert sich

## 📚 **Was kannst du hier lernen?**

### **Data Science & ML:**
1. **Data Quality Assessment** - Datenqualität bewerten
2. **Feature Engineering** - Merkmale aus Rohdaten extrahieren
3. **Statistical Analysis** - Entropie, Diversität, Muster
4. **Anomaly Detection** - Ungewöhnliche Daten erkennen
5. **Automated ML Pipelines** - Selbstoptimierende Systeme

### **System Design:**
1. **Caching Strategies** - Performance durch Zwischenspeicherung
2. **Database Design** - Effiziente Datenstrukturen
3. **Parameter Optimization** - Automatische System-Tuning
4. **Feedback Loops** - Selbstlernende Systeme
5. **Quality Gates** - Qualitätskontrolle in Pipelines

### **Python Advanced:**
1. **Regular Expressions** - Muster-Erkennung in Text
2. **Statistical Calculations** - Entropie, Scores, Metriken
3. **Database Operations** - SQLite für ML-Daten
4. **Caching Mechanisms** - Memory-Management
5. **Algorithm Design** - Effiziente Datenverarbeitung

## 🚀 **Praktische Übungen:**

### **Übung 1: Erweiterte Angriffsmuster**
```python
def _detect_advanced_attack_patterns(self, payload):
    """Erkennt erweiterte Angriffsmuster."""
    advanced_patterns = {
        'xss_advanced': [
            r'javascript:',
            r'vbscript:',
            r'onload\s*=',
            r'onerror\s*=',
            r'<iframe.*?src'
        ],
        'sql_injection_advanced': [
            r'union\s+all\s+select',
            r'order\s+by\s+\d+',
            r'having\s+\d+=\d+',
            r'group\s+by\s+\d+',
            r'waitfor\s+delay'
        ],
        'command_injection': [
            r';\s*(ls|dir|cat|type)',
            r'\|\s*(nc|netcat)',
            r'`.*`',
            r'\$\(.*\)',
            r'&&\s*(wget|curl)'
        ]
    }
    
    pattern_scores = {}
    for category, patterns in advanced_patterns.items():
        score = 0
        for pattern in patterns:
            if re.search(pattern, payload, re.IGNORECASE):
                score += 1
        pattern_scores[category] = score / len(patterns)
    
    return pattern_scores
```

### **Übung 2: Zeitbasierte Anomalie-Erkennung**
```python
def _analyze_temporal_patterns(self, timestamp_str):
    """Analysiert zeitbasierte Muster für Anomalien."""
    try:
        timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        
        # Ungewöhnliche Zeiten (nachts, Wochenende)
        hour = timestamp.hour
        weekday = timestamp.weekday()
        
        anomaly_score = 0.0
        
        # Nachtzeit (22:00 - 06:00)
        if hour >= 22 or hour <= 6:
            anomaly_score += 0.3
        
        # Wochenende
        if weekday >= 5:  # Samstag, Sonntag
            anomaly_score += 0.2
        
        # Feiertage (vereinfacht)
        if timestamp.month == 12 and timestamp.day in [24, 25, 31]:
            anomaly_score += 0.2
        
        # Sehr früh am Morgen
        if 2 <= hour <= 5:
            anomaly_score += 0.3
        
        return min(anomaly_score, 1.0)
        
    except Exception as e:
        return 0.0  # Bei Parsing-Fehlern neutral bewerten
```

### **Übung 3: Machine Learning für Datenqualität**
```python
def _train_quality_classifier(self):
    """Trainiert ML-Modell für Datenqualitäts-Bewertung."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    import numpy as np
    
    try:
        # Historische Daten laden
        conn = sqlite3.connect(self.filter_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT features, is_valid 
            FROM data_quality 
            WHERE features IS NOT NULL 
            LIMIT 5000
        ''')
        
        data = cursor.fetchall()
        conn.close()
        
        if len(data) < 100:
            return None
        
        # Features und Labels extrahieren
        X = []
        y = []
        
        for features_json, is_valid in data:
            features = json.loads(features_json)
            X.append([
                features.get('payload_length', 0),
                features.get('entropy', 0),
                features.get('pattern_matches', 0),
                features.get('char_diversity', 0),
                features.get('ip_reputation', 0.5)
            ])
            y.append(1 if is_valid else 0)
        
        X = np.array(X)
        y = np.array(y)
        
        # Train/Test Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Modell trainieren
        classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        classifier.fit(X_train, y_train)
        
        # Performance testen
        accuracy = classifier.score(X_test, y_test)
        print(f"[ML-FILTER] Qualitäts-Klassifizierer Genauigkeit: {accuracy:.3f}")
        
        return classifier
        
    except Exception as e:
        print(f"[ML-FILTER] Fehler beim Training: {e}")
        return None
```

## 🎯 **Zusammenfassung:**

`intelligent_data_filter.py` ist der **Qualitäts-Wächter** des Systems:
- **Bewertet automatisch** die Qualität aller eingehenden Daten
- **Filtert schlechte Daten** heraus bevor sie das KI-Training verschlechtern
- **Lernt kontinuierlich** was gute und schlechte Daten sind
- **Optimiert sich selbst** durch Feedback und Performance-Analyse
- **Protokolliert alle Entscheidungen** für Nachverfolgbarkeit
- **Nutzt mehrere Algorithmen** für robuste Bewertung

Es ist ein perfektes Beispiel für:
- **Data Quality Engineering** - Professionelle Datenqualitätskontrolle
- **Self-Improving Systems** - Systeme die sich selbst verbessern
- **Multi-Factor Analysis** - Verschiedene Bewertungskriterien
- **Production ML Pipelines** - Robuste ML-Datenverarbeitung
- **Intelligent Automation** - KI für KI-Datenqualität

**Das ist echte Data Science in Aktion - KI die KI-Daten bewertet!** 🧠
