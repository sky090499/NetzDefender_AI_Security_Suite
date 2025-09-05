# 📄 training_server_enhanced.py - Die KI-Lernmaschine

## 🎯 **Was ist diese Datei?**

`training_server_enhanced.py` ist der **KI-Training-Server** des NetzDefender AI Systems. Er sammelt Angriffsdaten, filtert sie intelligent und trainiert kontinuierlich bessere KI-Modelle.

## 🔍 **Was passiert in dieser Datei?**

### 1. **Intelligente Datenfilterung**
```python
class EnhancedTrainingServer:
    def __init__(self, config):
        self.config = config
        self.running = False
        self.learning_active = False
        
        # Intelligenter Datenfilter
        self.data_filter = IntelligentDataFilter(config)
        self.filter_api = DataFilterAPI(self.data_filter)
```

**Was passiert hier:**
- Ein intelligenter Datenfilter wird initialisiert
- API für Datenfilter-Funktionen wird erstellt
- Training-Server wird konfiguriert

**Warum Datenfilterung:**
- **Qualität**: Nur hochwertige Daten für Training verwenden
- **Effizienz**: Schlechte Daten verschlechtern KI-Modelle
- **False Positives**: Fehlalarme nicht als echte Angriffe lernen
- **Automatisierung**: Manuelles Filtern wäre zu aufwendig

### 2. **Training-Datenbank für Lerndaten**
```python
def _init_training_database(self):
    """Initialisiert Training-Datenbank."""
    conn = sqlite3.connect(self.training_db)
    cursor = conn.cursor()
    
    # Tabelle für Trainingsdaten
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS training_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hash TEXT UNIQUE,
            attack_type TEXT,
            source_ip TEXT,
            payload TEXT,
            features TEXT,
            labels TEXT,
            quality_score REAL,
            used_for_training BOOLEAN DEFAULT 0,
            training_timestamp TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
```

**Was passiert hier:**
- SQLite-Datenbank für Trainingsdaten wird erstellt
- Jeder Datensatz bekommt einen Hash (Eindeutigkeit)
- Quality Score wird gespeichert
- Nachverfolgung ob Daten bereits verwendet wurden

**Warum diese Struktur:**
- **Eindeutigkeit**: Keine doppelten Trainingsdaten
- **Qualitätskontrolle**: Nur gute Daten verwenden
- **Nachverfolgbarkeit**: Welche Daten wurden wann verwendet
- **Effizienz**: Schnelle Abfragen durch Indizierung

### 3. **Kontinuierlicher Lernprozess**
```python
def _continuous_learning_loop(self):
    """Kontinuierlicher Lernprozess."""
    while self.learning_active:
        try:
            # Neue Daten aus Queue verarbeiten
            if len(self.training_queue) >= self.config.get('batch_size', 100):
                batch_data = self.training_queue[:self.config.get('batch_size', 100)]
                self.training_queue = self.training_queue[self.config.get('batch_size', 100):]
                
                # Daten filtern
                filtered_data = []
                for data in batch_data:
                    filter_result = self.data_filter.filter_data(data)
                    if filter_result['use_for_training']:
                        filtered_data.append({
                            'data': data,
                            'quality_score': filter_result['quality_score'],
                            'features': filter_result['features']
                        })
                
                # Training durchführen
                if filtered_data:
                    self._train_model_batch(filtered_data)
                
            time.sleep(30)  # Alle 30 Sekunden prüfen
            
        except Exception as e:
            print(f"[LEARNING] Fehler im Lernprozess: {e}")
            time.sleep(60)
```

**Was passiert hier:**
- Endlos-Schleife für kontinuierliches Lernen
- Daten werden in Batches verarbeitet
- Intelligente Filterung vor Training
- Nur qualitativ hochwertige Daten werden verwendet

**Warum kontinuierliches Lernen:**
- **Aktualität**: KI lernt neue Angriffsmuster sofort
- **Adaptation**: System passt sich an neue Bedrohungen an
- **Automatisierung**: Kein manuelles Training nötig
- **Effizienz**: Batch-Processing für bessere Performance

### 4. **Intelligente Batch-Verarbeitung**
```python
def _train_model_batch(self, filtered_data):
    """Trainiert Modell mit gefiltertem Batch."""
    try:
        if len(filtered_data) < self.config.get('min_batch_size', 50):
            print(f"[TRAINING] Batch zu klein: {len(filtered_data)} Samples")
            return
        
        # Features und Labels extrahieren
        X = []
        y = []
        
        for item in filtered_data:
            X.append(item['features'])
            y.append(1 if item['data'].get('is_attack', False) else 0)
        
        # Modell trainieren
        if hasattr(self, 'current_model') and self.current_model:
            # Incremental Learning
            self.current_model.partial_fit(X, y)
        else:
            # Neues Modell erstellen
            from sklearn.ensemble import RandomForestClassifier
            self.current_model = RandomForestClassifier(n_estimators=100)
            self.current_model.fit(X, y)
        
        # Performance testen
        accuracy = self._evaluate_model_performance()
        
        # Statistiken updaten
        self.learning_stats['models_trained'] += 1
        self.learning_stats['accuracy_improvements'].append({
            'timestamp': datetime.now().isoformat(),
            'accuracy': accuracy,
            'samples_used': len(filtered_data)
        })
        
        print(f"[TRAINING] Modell trainiert: {accuracy:.3f} Genauigkeit mit {len(filtered_data)} Samples")
        
    except Exception as e:
        print(f"[TRAINING] Fehler beim Batch-Training: {e}")
```

**Was passiert hier:**
- Mindest-Batch-Größe wird geprüft
- Features und Labels werden extrahiert
- Incremental Learning oder neues Modell
- Performance wird evaluiert
- Statistiken werden aktualisiert

**Warum Batch-Training:**
- **Effizienz**: Mehrere Samples gleichzeitig verarbeiten
- **Stabilität**: Bessere Konvergenz als einzelne Samples
- **Memory**: Weniger Speicherverbrauch
- **Performance**: GPU/CPU können besser genutzt werden

### 5. **Modell-Performance Evaluation**
```python
def _evaluate_model_performance(self):
    """Evaluiert die Performance des aktuellen Modells."""
    try:
        # Test-Daten aus Datenbank holen
        conn = sqlite3.connect(self.training_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT features, labels FROM training_data 
            WHERE used_for_training = 1 
            ORDER BY RANDOM() 
            LIMIT 200
        ''')
        
        test_data = cursor.fetchall()
        conn.close()
        
        if len(test_data) < 50:
            return 0.75  # Default-Wert
        
        # Test-Features und -Labels extrahieren
        X_test = []
        y_test = []
        
        for features_json, labels_json in test_data:
            features = json.loads(features_json)
            labels = json.loads(labels_json)
            
            X_test.append(features)
            y_test.append(labels)
        
        # Accuracy berechnen
        if hasattr(self, 'current_model') and self.current_model:
            predictions = self.current_model.predict(X_test)
            accuracy = sum(1 for i, pred in enumerate(predictions) if pred == y_test[i]) / len(predictions)
            return accuracy
        
        return 0.75
        
    except Exception as e:
        print(f"[EVALUATION] Fehler bei Performance-Evaluation: {e}")
        return 0.75
```

**Was passiert hier:**
- Zufällige Test-Daten aus Datenbank holen
- Features und Labels extrahieren
- Vorhersagen mit aktuellem Modell machen
- Accuracy (Genauigkeit) berechnen

**Warum Performance-Evaluation:**
- **Qualitätskontrolle**: Sicherstellen dass Modell gut ist
- **Vergleichbarkeit**: Verschiedene Modelle vergleichen
- **Entscheidung**: Nur bessere Modelle verwenden
- **Monitoring**: Performance-Trends verfolgen

### 6. **API für externe Integration**
```python
def setup_training_api(self):
    """Richtet Training-API ein."""
    from flask import Flask, request, jsonify
    
    app = Flask(__name__)
    
    @app.route('/api/training/submit', methods=['POST'])
    def submit_training_data():
        """Nimmt neue Trainingsdaten entgegen."""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "Keine Daten empfangen"}), 400
            
            # Daten zur Queue hinzufügen
            self.training_queue.append(data)
            
            # Queue-Größe prüfen
            if len(self.training_queue) > self.max_queue_size:
                self.training_queue.pop(0)  # Älteste Daten entfernen
            
            self.learning_stats['total_data_received'] += 1
            
            return jsonify({
                "success": True,
                "message": "Daten zur Training-Queue hinzugefügt",
                "queue_size": len(self.training_queue)
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/training/status', methods=['GET'])
    def get_training_status():
        """Gibt Training-Status zurück."""
        return jsonify({
            "success": True,
            "status": {
                "learning_active": self.learning_active,
                "queue_size": len(self.training_queue),
                "stats": self.learning_stats
            }
        })
```

**Was passiert hier:**
- Flask-API für Training-Server
- Endpunkt zum Einreichen neuer Daten
- Status-Endpunkt für Monitoring
- Queue-Management für Daten

**Warum API-Integration:**
- **Skalierbarkeit**: Mehrere Datenquellen können Daten senden
- **Flexibilität**: Verschiedene Systeme können integrieren
- **Monitoring**: Status kann abgefragt werden
- **Automatisierung**: Kein manueller Daten-Import

## ❓ **Warum ist das Training so komplex?**

### **Machine Learning Best Practices:**
1. **Data Quality**: Nur gute Daten ergeben gute Modelle
2. **Incremental Learning**: Kontinuierliche Verbesserung
3. **Performance Monitoring**: Qualität überwachen
4. **Batch Processing**: Effiziente Verarbeitung

### **Production ML Challenges:**
1. **Data Drift**: Daten ändern sich über Zeit
2. **Concept Drift**: Angriffsmuster entwickeln sich weiter
3. **Scalability**: Große Datenmengen verarbeiten
4. **Reliability**: System muss 24/7 laufen

## 🔗 **Verbindungen zu anderen Dateien:**

### **Input (Daten kommen von):**
- `live_server_enhanced.py` → Echte Angriffsdaten
- `intelligent_data_filter.py` → Gefilterte, qualitätsgeprüfte Daten
- Externe Systeme → API-Aufrufe mit neuen Daten

### **Output (Daten gehen an):**
- `model_sync_manager.py` → Neue, bessere KI-Modelle
- `training_data.db` → Alle Trainingsdaten und Statistiken
- `admin_dashboard_api.py` → Training-Metriken

### **Datenfluss:**
1. **Live Server** sammelt echte Angriffsdaten
2. **Training Server** empfängt Daten über API
3. **Data Filter** prüft und bewertet Datenqualität
4. **Training Loop** erstellt bessere KI-Modelle
5. **Sync Manager** verteilt neue Modelle an Live Server

## 📚 **Was kannst du hier lernen?**

### **Machine Learning Engineering:**
1. **Production ML Pipelines** - ML in produktiven Systemen
2. **Data Quality Management** - Datenqualität sicherstellen
3. **Incremental Learning** - Kontinuierliches Modell-Update
4. **Model Evaluation** - Performance-Bewertung
5. **Feature Engineering** - Merkmale aus Rohdaten extrahieren

### **System Design:**
1. **Queue Management** - Daten-Warteschlangen verwalten
2. **Batch Processing** - Effiziente Stapelverarbeitung
3. **API Design** - Schnittstellen für ML-Systeme
4. **Database Design** - Datenstrukturen für ML
5. **Error Handling** - Robuste ML-Pipelines

### **Python Advanced:**
1. **Threading** - Parallele Verarbeitung
2. **Database Integration** - SQLite für ML-Daten
3. **JSON Handling** - Strukturierte Datenverarbeitung
4. **Exception Handling** - Fehlerbehandlung in ML
5. **Class Design** - Objektorientierte ML-Systeme

## 🚀 **Praktische Übungen:**

### **Übung 1: Erweiterte Modell-Metriken**
```python
def _calculate_detailed_metrics(self, X_test, y_test, predictions):
    """Berechnet detaillierte Modell-Metriken."""
    from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
    
    metrics = {
        'accuracy': sum(1 for i, pred in enumerate(predictions) if pred == y_test[i]) / len(predictions),
        'precision': precision_score(y_test, predictions, average='weighted'),
        'recall': recall_score(y_test, predictions, average='weighted'),
        'f1_score': f1_score(y_test, predictions, average='weighted')
    }
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, predictions)
    metrics['confusion_matrix'] = cm.tolist()
    
    # False Positive Rate
    tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)
    metrics['false_positive_rate'] = fp / (fp + tn) if (fp + tn) > 0 else 0
    
    return metrics
```

### **Übung 2: Adaptive Learning Rate**
```python
def _adaptive_learning(self, current_accuracy, previous_accuracy):
    """Passt Lernparameter basierend auf Performance an."""
    
    if current_accuracy > previous_accuracy + 0.05:
        # Gute Verbesserung - Learning Rate beibehalten
        self.config['learning_rate'] = self.config.get('learning_rate', 0.01)
        print("[ADAPTIVE] Learning Rate beibehalten")
        
    elif current_accuracy < previous_accuracy - 0.02:
        # Performance verschlechtert - Learning Rate reduzieren
        self.config['learning_rate'] = self.config.get('learning_rate', 0.01) * 0.8
        print(f"[ADAPTIVE] Learning Rate reduziert auf {self.config['learning_rate']:.4f}")
        
    elif abs(current_accuracy - previous_accuracy) < 0.01:
        # Stagnation - Learning Rate erhöhen
        self.config['learning_rate'] = min(self.config.get('learning_rate', 0.01) * 1.2, 0.1)
        print(f"[ADAPTIVE] Learning Rate erhöht auf {self.config['learning_rate']:.4f}")
```

### **Übung 3: Model Ensemble**
```python
def _create_ensemble_model(self, training_data):
    """Erstellt Ensemble aus mehreren Modellen."""
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.svm import SVC
    from sklearn.linear_model import LogisticRegression
    
    # Verschiedene Modelle
    models = {
        'random_forest': RandomForestClassifier(n_estimators=100),
        'gradient_boosting': GradientBoostingClassifier(n_estimators=100),
        'svm': SVC(probability=True),
        'logistic_regression': LogisticRegression()
    }
    
    X = [item['features'] for item in training_data]
    y = [1 if item['data'].get('is_attack', False) else 0 for item in training_data]
    
    # Alle Modelle trainieren
    trained_models = {}
    for name, model in models.items():
        try:
            model.fit(X, y)
            accuracy = model.score(X, y)
            trained_models[name] = {
                'model': model,
                'accuracy': accuracy
            }
            print(f"[ENSEMBLE] {name}: {accuracy:.3f} Genauigkeit")
        except Exception as e:
            print(f"[ENSEMBLE] Fehler bei {name}: {e}")
    
    return trained_models
```

## 🎯 **Zusammenfassung:**

`training_server_enhanced.py` ist die **KI-Lernmaschine** des Systems:
- **Sammelt kontinuierlich** neue Angriffsdaten
- **Filtert intelligent** nur qualitativ hochwertige Daten
- **Trainiert automatisch** bessere KI-Modelle
- **Evaluiert Performance** und verbessert sich selbst
- **Bietet API** für externe Datenquellen
- **Protokolliert alles** für Nachverfolgbarkeit

Es ist ein perfektes Beispiel für:
- **Production Machine Learning** - ML in echten Systemen
- **Continuous Learning** - Nie aufhören zu lernen
- **Data Quality Management** - Nur gute Daten verwenden
- **Automated ML Pipelines** - Selbstlernende Systeme
- **API-First ML** - ML als Service

**Das ist echtes Machine Learning Engineering!** 🤖
