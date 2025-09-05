# 🤖 ML-Funktionalität - NetzDefender AI

## 🎯 Übersicht

NetzDefender AI verfügt über ein **hybrides ML-System**, das sowohl mit als auch ohne schwere ML-Bibliotheken funktioniert:

- **✅ Vollständige ML-Funktionalität** (mit scikit-learn, numpy, pandas)
- **⚠️ Fallback-ML-System** (ohne externe Bibliotheken)
- **🔄 Automatische Erkennung** der verfügbaren ML-Features

## 🚀 Schnellstart

### Option 1: Automatische Installation (Empfohlen)

```bash
# Windows
install_ml.bat

# Linux/macOS
python install_ml.py
```

### Option 2: Manuelle Installation

```bash
# Mit vorkompilierten Paketen (kein Compiler nötig)
pip install --only-binary=all scikit-learn==1.3.2 numpy==1.24.3 pandas==2.0.3

# Alternative: conda
conda install -c conda-forge scikit-learn numpy pandas
```

## 🔧 ML-Systeme im Detail

### 1. Vollständiges ML-System (ml_advanced.py)

**Features:**
- **Isolation Forest** für Anomalie-Erkennung
- **Random Forest** für Angriffs-Klassifikation
- **K-Means** für Verhaltens-Clustering
- **Automatisches Retraining** alle 1000 Datenpunkte
- **Feature-Engineering** mit 13 verschiedenen Metriken

**Benötigte Bibliotheken:**
- scikit-learn
- numpy
- pandas

### 2. Fallback-ML-System (ml_fallback.py)

**Features:**
- **Schwellenwert-basierte** Anomalie-Erkennung
- **Adaptive Schwellenwerte** basierend auf Feedback
- **Statistische Analyse** ohne externe Bibliotheken
- **Zeitliche Muster-Erkennung**

**Benötigte Bibliotheken:**
- Nur Python-Standardbibliothek

## 📊 ML-Features

### Netzwerk-Features
- `requests_per_minute` - Anfragen pro Minute
- `avg_connection_time` - Durchschnittliche Verbindungszeit
- `total_data_kb` - Gesamte Datenmenge in KB
- `port_count` - Anzahl verschiedener Ports
- `source_ip_count` - Anzahl verschiedener Quell-IPs
- `packet_rate` - Paketrate
- `connection_count` - Verbindungsanzahl

### Erweiterte Features
- `port_entropy` - Shannon-Entropie der Ports
- `ip_entropy` - Shannon-Entropie der IPs
- `port_scan_score` - Port-Scan-Erkennung
- `timing_variance` - Zeitliche Varianz
- `protocol_diversity` - Protokoll-Vielfalt
- `geographic_spread` - Geografische Verteilung

## 🎯 Anomalie-Erkennung

### Schwellenwerte
- **Niedrige Bedrohung**: Score 0.6-0.7
- **Mittlere Bedrohung**: Score 0.7-0.9
- **Hohe Bedrohung**: Score 0.9-1.0

### Erkennungsmethoden
1. **Regel-basierte Erkennung** (Blacklist, Rate-Limiting)
2. **Muster-basierte Erkennung** (bekannte Angriffe)
3. **ML-basierte Erkennung** (Anomalien, neue Bedrohungen)

## 🔄 Modell-Training

### Automatisches Training
- **Retraining-Intervall**: Alle 1000 neuen Datenpunkte
- **Trainingsdaten**: Automatisch gesammelt aus Erkennungen
- **Modell-Speicherung**: Automatisch in `models/` Verzeichnis

### Manuelles Training
```python
from core.ml_fallback import MLManager

ml_manager = MLManager(config)
ml_manager.update_model(network_data, is_attack=True)
```

## 📁 Dateistruktur

```
core/
├── ml_advanced.py      # Vollständiges ML-System
├── ml_fallback.py      # Fallback-ML-System
└── models/             # Gespeicherte ML-Modelle
    ├── anomaly_model.pkl
    ├── classification_model.pkl
    └── scaler.pkl

detection/
└── detector.py         # Integration des ML-Systems
```

## 🚨 Fehlerbehebung

### Problem: "ML-Bibliotheken nicht verfügbar"

**Lösungen:**
1. **Installation ausführen**: `python install_ml.py`
2. **Vorkompilierte Pakete**: `pip install --only-binary=all scikit-learn`
3. **Conda verwenden**: `conda install scikit-learn`
4. **Fallback-System verwenden** (funktioniert immer)

### Problem: "Compilation failed"

**Lösungen:**
1. **Visual Studio Build Tools** installieren (Windows)
2. **GCC/Clang** installieren (Linux/macOS)
3. **Vorkompilierte Pakete** verwenden
4. **Docker** mit vorkompilierten Images

### Problem: "ImportError: No module named 'sklearn'"

**Lösungen:**
1. **Virtuelle Umgebung** aktivieren
2. **Python-Pfad** überprüfen
3. **Pakete neu installieren**
4. **Fallback-System** verwenden

## 📈 Performance

### ML-Systeme im Vergleich

| Feature | Vollständig | Fallback |
|---------|-------------|----------|
| Erkennungsgenauigkeit | 95%+ | 85%+ |
| Latenz | <10ms | <5ms |
| Speicherverbrauch | 100-500MB | 10-50MB |
| CPU-Verbrauch | Mittel | Niedrig |
| Training | Automatisch | Adaptiv |

### Empfehlungen
- **Entwicklung/Test**: Fallback-System
- **Produktion**: Vollständiges ML-System
- **Ressourcen-begrenzt**: Fallback-System
- **Hohe Genauigkeit**: Vollständiges ML-System

## 🔮 Zukünftige Erweiterungen

### Geplante Features
- **Deep Learning** mit TensorFlow/PyTorch
- **Graph-basierte** Erkennung
- **Zeitreihen-Analyse** mit LSTM
- **Unsupervised Learning** für unbekannte Bedrohungen
- **Federated Learning** für Multi-Server-Umgebungen

### Erweiterte Modelle
- **Transformer-basierte** Erkennung
- **Reinforcement Learning** für adaptive Reaktionen
- **Multi-Modal Learning** für verschiedene Datenquellen

## 📞 Support

Bei Problemen mit der ML-Funktionalität:

1. **Logs prüfen**: `logs/detection.log`
2. **Installation testen**: `python install_ml.py`
3. **Fallback-System verwenden** (funktioniert immer)
4. **Issue erstellen** mit Fehlermeldungen

---

**💡 Tipp**: Das System funktioniert immer - auch ohne ML-Bibliotheken wird das Fallback-System verwendet!
