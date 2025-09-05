import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import logging
from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import pandas as pd

class BehavioralAnalyzer:
    """
    Erkennt anomales Verhalten und unbekannte Bedrohungen durch Verhaltensanalyse.
    Verwendet Machine Learning, um Abweichungen vom normalen Verhalten zu erkennen.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialisiert den Behavioral Analyzer.
        
        Args:
            config: Konfigurationsdictionary
        """
        self.config = config
        self.model_path = Path(config.get('model_path', 'models/behavioral_model.joblib'))
        self.scaler_path = Path(config.get('scaler_path', 'models/behavioral_scaler.joblib'))
        self.threshold = config.get('anomaly_threshold', -0.3)
        
        # Logging konfigurieren
        self.logger = logging.getLogger('behavioral_analysis')
        self.logger.setLevel(logging.INFO)
        
        # Modell und Scaler laden oder neu initialisieren
        self.model, self.scaler = self._load_or_initialize_model()
    
    def analyze_behavior(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analysiert das Verhalten anhand von Merkmalen.
        
        Args:
            features: Dictionary mit Verhaltensmerkmalen
            
        Returns:
            Analyseergebnis mit Anomalie-Score und -Status
        """
        try:
            # Features vorverarbeiten
            df = pd.DataFrame([features])
            
            # Kategorische Features encoden
            df_processed = self._preprocess_features(df)
            
            # Skalieren
            X = self.scaler.transform(df_processed)
            
            # Anomalie-Score berechnen
            scores = self.model.decision_function(X)
            anomaly_score = float(scores[0])
            
            # Entscheidung treffen
            is_anomaly = anomaly_score < self.threshold
            
            return {
                'anomaly_score': anomaly_score,
                'is_anomaly': bool(is_anomaly),
                'features': features,
                'timestamp': datetime.utcnow().isoformat(),
                'model_version': '1.0.0'
            }
            
        except Exception as e:
            self.logger.error(f"Fehler bei der Verhaltensanalyse: {str(e)}")
            return {
                'error': str(e),
                'anomaly_score': None,
                'is_anomaly': False
            }
    
    def train_model(self, training_data: List[Dict[str, Any]]) -> bool:
        """
        Trainiert das Anomalie-Erkennungsmodell.
        
        Args:
            training_data: Liste von Dictionaries mit Trainingsdaten
            
        Returns:
            True bei Erfolg, sonst False
        """
        try:
            # Daten vorbereiten
            df = pd.DataFrame(training_data)
            X = self._preprocess_features(df)
            
            # Features skalieren
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
            
            # Modell trainieren
            self.model = IsolationForest(
                n_estimators=100,
                contamination=0.1,
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_scaled)
            
            # Modell speichern
            self._save_model()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Fehler beim Modelltraining: {str(e)}")
            return False
    
    def _preprocess_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Verarbeitet die Eingabemerkmale für das Modell.
        
        Args:
            df: DataFrame mit Rohdaten
            
        Returns:
            Verarbeiteter DataFrame
        """
        # Hier können spezifische Vorverarbeitungsschritte hinzugefügt werden
        # Beispiel: One-Hot-Encoding für kategorische Variablen
        
        # Entferne nicht-numerische Spalten für die einfache Demo
        df = df.select_dtypes(include=[np.number])
        
        # Fehlende Werte mit 0 ersetzen (bessere Strategien möglich)
        df = df.fillna(0)
        
        return df
    
    def _load_or_initialize_model(self):
        """Lädt ein trainiertes Modell oder initialisiert ein neues."""
        try:
            # Versuche, gespeichertes Modell zu laden
            model = joblib.load(self.model_path)
            scaler = joblib.load(self.scaler_path)
            self.logger.info("Geladenes Modell für Verhaltensanalyse")
            return model, scaler
            
        except (FileNotFoundError, Exception) as e:
            self.logger.warning(f"Kein Modell gefunden, initialisiere neues Modell: {str(e)}")
            
            # Initialisiere neues Modell
            scaler = StandardScaler()
            model = IsolationForest(
                n_estimators=100,
                contamination=0.1,
                random_state=42,
                n_jobs=-1
            )
            
            return model, scaler
    
    def _save_model(self):
        """Speichert das Modell und den Scaler."""
        # Erstelle Verzeichnis, falls nicht vorhanden
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Speichere Modell und Scaler
        joblib.dump(self.model, self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        
        self.logger.info(f"Modell gespeichert unter {self.model_path}")

# Beispielverwendung
if __name__ == "__main__":
    # Konfiguration
    config = {
        'model_path': 'models/behavioral_model.joblib',
        'scaler_path': 'models/behavioral_scaler.joblib',
        'anomaly_threshold': -0.3
    }
    
    # Analyzer initialisieren
    analyzer = BehavioralAnalyzer(config)
    
    # Beispiel für eine Verhaltensanalyse
    behavior_sample = {
        'cpu_usage': 85.5,
        'memory_usage': 45.2,
        'network_connections': 12,
        'file_operations': 5,
        'process_count': 42
    }
    
    result = analyzer.analyze_behavior(behavior_sample)
    print(json.dumps(result, indent=2))
