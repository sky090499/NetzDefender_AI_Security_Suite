# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
Erweiterte ML-Funktionalität für NetzDefender AI
Benötigt scikit-learn, numpy, pandas
"""

import os
import json
import pickle
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

try:
    import numpy as np
    import pandas as pd
    from sklearn.ensemble import IsolationForest, RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report
    from sklearn.cluster import KMeans
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

class AdvancedMLDetector:
    """Erweiterter ML-Detektor mit scikit-learn."""
    
    def __init__(self, config: dict):
        if not ML_AVAILABLE:
            raise ImportError("scikit-learn, numpy oder pandas nicht verfügbar")
        
        self.config = config
        self.models = {}
        self.scalers = {}
        self.feature_history: List[Dict[str, Any]] = []
        self.training_data: List[Dict[str, Any]] = []
        
        # Modell-Pfade
        base_dir = Path(__file__).parent.parent
        self.models_dir = base_dir / 'models'
        self.models_dir.mkdir(exist_ok=True)
        
        # Initialisiere Modelle
        self._initialize_models()
        
        # Lade gespeicherte Modelle falls vorhanden
        self._load_saved_models()
    
    def _initialize_models(self):
        """Initialisiert alle ML-Modelle."""
        # Isolation Forest für Anomalie-Erkennung
        self.models['anomaly'] = IsolationForest(
            contamination=0.1,  # 10% Anomalien erwartet
            random_state=42,
            n_estimators=100
        )
        
        # Random Forest für Angriffs-Klassifikation
        self.models['classification'] = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10
        )
        
        # K-Means für Clustering
        self.models['clustering'] = KMeans(
            n_clusters=5,  # 5 verschiedene Verhaltensmuster
            random_state=42
        )
        
        # Standard Scaler für Feature-Normalisierung
        self.scalers['standard'] = StandardScaler()
        
        print("🔧 Erweiterte ML-Modelle initialisiert")
    
    def extract_features(self, network_data: Dict[str, Any]) -> np.ndarray:
        """Extrahiert erweiterte Features aus Netzwerkdaten."""
        features = []
        
        # Basis-Netzwerk-Features
        features.extend([
            network_data.get('requests_per_minute', 0),
            network_data.get('avg_connection_time', 0),
            network_data.get('total_data_kb', 0),
            len(network_data.get('ports', [])),
            len(network_data.get('source_ips', [])),
            network_data.get('packet_rate', 0),
            network_data.get('connection_count', 0)
        ])
        
        # Erweiterte Features
        features.extend([
            self._calculate_entropy(network_data.get('ports', [])),
            self._calculate_entropy(network_data.get('source_ips', [])),
            self._calculate_port_scan_score(network_data),
            self._calculate_timing_variance(network_data),
            self._calculate_protocol_diversity(network_data),
            self._calculate_geographic_spread(network_data)
        ])
        
        # Konvertiere zu numpy array
        feature_array = np.array(features, dtype=np.float64)
        
        # Behandle NaN-Werte
        feature_array = np.nan_to_num(feature_array, nan=0.0)
        
        return feature_array.reshape(1, -1)
    
    def _calculate_entropy(self, values: List) -> float:
        """Berechnet die Shannon-Entropie einer Liste."""
        if not values:
            return 0.0
        
        # Zähle Häufigkeiten
        unique_values, counts = np.unique(values, return_counts=True)
        probabilities = counts / len(values)
        
        # Berechne Entropie
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        return entropy
    
    def _calculate_port_scan_score(self, network_data: Dict[str, Any]) -> float:
        """Berechnet einen Port-Scan-Score."""
        ports = network_data.get('ports', [])
        if len(ports) < 2:
            return 0.0
        
        # Sortiere Ports
        sorted_ports = sorted(ports)
        
        # Berechne durchschnittliche Port-Lücke
        gaps = [sorted_ports[i+1] - sorted_ports[i] for i in range(len(sorted_ports)-1)]
        avg_gap = np.mean(gaps) if gaps else 0
        
        # Niedrige durchschnittliche Lücke deutet auf Port-Scan hin
        return max(0, 1.0 - (avg_gap / 1000))  # Normalisiere auf 0-1
    
    def _calculate_timing_variance(self, network_data: Dict[str, Any]) -> float:
        """Berechnet die Varianz der Timing-Muster."""
        timestamps = network_data.get('timestamps', [])
        if len(timestamps) < 2:
            return 0.0
        
        # Konvertiere zu numpy array
        times = np.array(timestamps, dtype=np.float64)
        
        # Berechne Varianz
        variance = np.var(times)
        return min(1.0, variance / 1000)  # Normalisiere
    
    def _calculate_protocol_diversity(self, network_data: Dict[str, Any]) -> float:
        """Berechnet die Protokoll-Vielfalt."""
        protocols = network_data.get('protocols', [])
        if not protocols:
            return 0.0
        
        unique_protocols = len(set(protocols))
        total_connections = len(protocols)
        
        return unique_protocols / total_connections if total_connections > 0 else 0
    
    def _calculate_geographic_spread(self, network_data: Dict[str, Any]) -> float:
        """Berechnet die geografische Verteilung der IPs."""
        # Vereinfachte Implementierung - könnte mit GeoIP-Daten erweitert werden
        source_ips = network_data.get('source_ips', [])
        if len(source_ips) < 2:
            return 0.0
        
        # Zähle verschiedene IP-Bereiche (erste 3 Oktette)
        ip_ranges = set()
        for ip in source_ips:
            if isinstance(ip, str) and '.' in ip:
                parts = ip.split('.')
                if len(parts) >= 3:
                    ip_ranges.add(f"{parts[0]}.{parts[1]}.{parts[2]}")
        
        return len(ip_ranges) / len(source_ips)
    
    def detect_anomaly(self, features: np.ndarray) -> Tuple[bool, float, str]:
        """Erkennt Anomalien mit Isolation Forest."""
        try:
            # Normalisiere Features
            if hasattr(self.scalers['standard'], 'mean_'):
                features_scaled = self.scalers['standard'].transform(features)
            else:
                # Erste Verwendung - fit und transform
                features_scaled = self.scalers['standard'].fit_transform(features)
            
            # Vorhersage mit Isolation Forest
            # -1 = Anomalie, 1 = Normal
            prediction = self.models['anomaly'].predict(features_scaled)
            is_anomaly = prediction[0] == -1
            
            # Berechne Anomalie-Score
            anomaly_scores = self.models['anomaly'].score_samples(features_scaled)
            anomaly_score = 1.0 - anomaly_scores[0]  # Invertiere für bessere Lesbarkeit
            
            # Erkläre die Entscheidung
            explanation = self._explain_anomaly(features[0], anomaly_score)
            
            return is_anomaly, anomaly_score, explanation
            
        except Exception as e:
            print(f"Fehler bei Anomalie-Erkennung: {e}")
            return False, 0.0, f"ML-Fehler: {e}"
    
    def _explain_anomaly(self, features: np.ndarray, score: float) -> str:
        """Erklärt, warum eine Anomalie erkannt wurde."""
        explanations = []
        
        # Feature-Namen für bessere Erklärungen
        feature_names = [
            'requests_per_minute', 'avg_connection_time', 'total_data_kb',
            'port_count', 'source_ip_count', 'packet_rate', 'connection_count',
            'port_entropy', 'ip_entropy', 'port_scan_score', 'timing_variance',
            'protocol_diversity', 'geographic_spread'
        ]
        
        # Finde die wichtigsten Features
        for i, (name, value) in enumerate(zip(feature_names, features)):
            if i < len(features):
                if value > 1000:  # Hohe Werte
                    explanations.append(f"{name}: {value:.1f} (sehr hoch)")
                elif value > 100:  # Mittlere Werte
                    explanations.append(f"{name}: {value:.1f} (hoch)")
                elif value < 1:  # Niedrige Werte
                    explanations.append(f"{name}: {value:.3f} (sehr niedrig)")
        
        if explanations:
            return f"Anomalie-Score: {score:.3f}. Auffällige Features: {'; '.join(explanations[:3])}"
        else:
            return f"Anomalie-Score: {score:.3f} (kombinierte Abweichung)"
    
    def classify_attack(self, features: np.ndarray) -> Tuple[str, float, Dict[str, float]]:
        """Klassifiziert den Angriffstyp."""
        try:
            # Normalisiere Features
            if hasattr(self.scalers['standard'], 'mean_'):
                features_scaled = self.scalers['standard'].transform(features)
            else:
                features_scaled = self.scalers['standard'].fit_transform(features)
            
            # Vorhersage mit Random Forest
            prediction = self.models['classification'].predict(features_scaled)
            probabilities = self.models['classification'].predict_proba(features_scaled)
            
            # Angriffstypen
            attack_types = ['normal', 'port_scan', 'ddos', 'bruteforce', 'data_exfiltration']
            
            if len(attack_types) > prediction[0]:
                attack_type = attack_types[prediction[0]]
            else:
                attack_type = 'unknown'
            
            confidence = np.max(probabilities)
            
            # Wahrscheinlichkeiten für alle Typen
            type_probabilities = {}
            for i, attack in enumerate(attack_types):
                if i < len(probabilities[0]):
                    type_probabilities[attack] = float(probabilities[0][i])
            
            return attack_type, confidence, type_probabilities
            
        except Exception as e:
            print(f"Fehler bei Angriffs-Klassifikation: {e}")
            return 'unknown', 0.0, {}
    
    def update_model(self, features: np.ndarray, is_attack: bool, attack_type: str = None):
        """Aktualisiert das Modell mit neuen Daten."""
        try:
            # Speichere Features und Label
            feature_dict = {
                'features': features.flatten().tolist(),
                'is_attack': is_attack,
                'attack_type': attack_type or ('attack' if is_attack else 'normal'),
                'timestamp': datetime.now().isoformat()
            }
            
            self.feature_history.append(feature_dict)
            
            # Begrenze Historie
            if len(self.feature_history) > 10000:
                self.feature_history = self.feature_history[-10000:]
            
            # Retrainiere Modelle alle 1000 neuen Datenpunkte
            if len(self.feature_history) % 1000 == 0:
                self._retrain_models()
                
        except Exception as e:
            print(f"Fehler beim Aktualisieren des Modells: {e}")
    
    def _retrain_models(self):
        """Trainiert die Modelle neu mit gesammelten Daten."""
        try:
            if len(self.feature_history) < 100:
                return
            
            print("🔄 Starte Modell-Retraining...")
            
            # Bereite Trainingsdaten vor
            X = []
            y = []
            y_class = []
            
            for data in self.feature_history:
                features = np.array(data['features'])
                X.append(features)
                y.append(1 if data['is_attack'] else -1)  # Isolation Forest
                y_class.append(data['attack_type'])
            
            X = np.array(X)
            y = np.array(y)
            
            # Teile Daten in Training und Test
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Normalisiere Features
            X_train_scaled = self.scalers['standard'].fit_transform(X_train)
            X_test_scaled = self.scalers['standard'].transform(X_test)
            
            # Trainiere Isolation Forest
            self.models['anomaly'].fit(X_train_scaled)
            
            # Trainiere Random Forest (falls genug Daten)
            unique_classes = len(set(y_class))
            if unique_classes > 1:
                self.models['classification'].fit(X_train_scaled, y_class)
            
            # Trainiere K-Means
            self.models['clustering'].fit(X_train_scaled)
            
            # Bewerte Modelle
            anomaly_score = self.models['anomaly'].score(X_test_scaled)
            print(f"✅ Modell-Retraining abgeschlossen. Anomalie-Score: {anomaly_score:.3f}")
            
            # Speichere aktualisierte Modelle
            self._save_models()
            
        except Exception as e:
            print(f"Fehler beim Modell-Retraining: {e}")
    
    def _save_models(self):
        """Speichert die trainierten Modelle."""
        try:
            for name, model in self.models.items():
                model_path = self.models_dir / f"{name}_model.pkl"
                with open(model_path, 'wb') as f:
                    pickle.dump(model, f)
            
            # Speichere Scaler
            scaler_path = self.models_dir / "scaler.pkl"
            with open(scaler_path, 'wb') as f:
                pickle.dump(self.scalers['standard'], f)
            
            print("💾 Modelle gespeichert")
            
        except Exception as e:
            print(f"Fehler beim Speichern der Modelle: {e}")
    
    def _load_saved_models(self):
        """Lädt gespeicherte Modelle."""
        try:
            for name in self.models.keys():
                model_path = self.models_dir / f"{name}_model.pkl"
                if model_path.exists():
                    with open(model_path, 'rb') as f:
                        self.models[name] = pickle.load(f)
            
            # Lade Scaler
            scaler_path = self.models_dir / "scaler.pkl"
            if scaler_path.exists():
                with open(scaler_path, 'rb') as f:
                    self.scalers['standard'] = pickle.load(f)
            
            print("📥 Gespeicherte Modelle geladen")
            
        except Exception as e:
            print(f"Fehler beim Laden der Modelle: {e}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Gibt detaillierte Modell-Informationen zurück."""
        info = {
            'models_loaded': list(self.models.keys()),
            'feature_history_size': len(self.feature_history),
            'last_update': datetime.now().isoformat(),
            'model_paths': str(self.models_dir)
        }
        
        # Modell-spezifische Informationen
        for name, model in self.models.items():
            if hasattr(model, 'n_estimators'):
                info[f'{name}_estimators'] = model.n_estimators
            if hasattr(model, 'n_clusters'):
                info[f'{name}_clusters'] = model.n_clusters
        
        return info
