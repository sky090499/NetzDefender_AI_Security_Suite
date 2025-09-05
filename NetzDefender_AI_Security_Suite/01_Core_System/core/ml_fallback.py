# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

"""
ML-Fallback-System für NetzDefender AI
Funktioniert auch ohne schwere ML-Bibliotheken
"""

import math
import statistics
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
import random

class SimpleMLDetector:
    """Einfacher ML-Detektor ohne externe Bibliotheken."""
    
    def __init__(self, config: dict):
        self.config = config
        self.feature_history: List[Dict[str, float]] = []
        self.thresholds = self._initialize_thresholds()
        self.learning_rate = 0.1
        self.max_history = 1000
        
    def _initialize_thresholds(self) -> Dict[str, float]:
        """Initialisiert Standard-Schwellenwerte."""
        return {
            'request_rate': 100.0,      # Anfragen pro Minute
            'connection_duration': 300.0,  # Sekunden
            'data_volume': 1024.0,     # KB
            'unique_ports': 10.0,      # Anzahl verschiedener Ports
            'ip_diversity': 0.8,       # Verhältnis verschiedener IPs
            'time_pattern': 0.6        # Zeitliche Muster-Ähnlichkeit
        }
    
    def extract_features(self, network_data: Dict[str, Any]) -> Dict[str, float]:
        """Extrahiert Features aus Netzwerkdaten."""
        features = {}
        
        # Basis-Features
        features['request_rate'] = network_data.get('requests_per_minute', 0)
        features['connection_duration'] = network_data.get('avg_connection_time', 0)
        features['data_volume'] = network_data.get('total_data_kb', 0)
        features['unique_ports'] = len(network_data.get('ports', []))
        
        # IP-Diversität berechnen
        ips = network_data.get('source_ips', [])
        if ips:
            unique_ips = len(set(ips))
            total_ips = len(ips)
            features['ip_diversity'] = unique_ips / total_ips if total_ips > 0 else 0
        else:
            features['ip_diversity'] = 0
        
        # Zeitliche Muster
        features['time_pattern'] = self._calculate_time_pattern(network_data)
        
        return features
    
    def _calculate_time_pattern(self, network_data: Dict[str, Any]) -> float:
        """Berechnet zeitliche Muster-Ähnlichkeit."""
        timestamps = network_data.get('timestamps', [])
        if len(timestamps) < 3:
            return 0.5
        
        # Berechne Zeitabstände
        intervals = []
        for i in range(1, len(timestamps)):
            if isinstance(timestamps[i], (int, float)) and isinstance(timestamps[i-1], (int, float)):
                intervals.append(abs(timestamps[i] - timestamps[i-1]))
        
        if not intervals:
            return 0.5
        
        # Standardabweichung der Intervalle (niedrig = regelmäßig, hoch = unregelmäßig)
        std_dev = statistics.stdev(intervals) if len(intervals) > 1 else 0
        mean_interval = statistics.mean(intervals)
        
        if mean_interval == 0:
            return 0.5
        
        # Normalisiere auf 0-1 (0 = sehr regelmäßig, 1 = sehr unregelmäßig)
        pattern_score = min(1.0, std_dev / mean_interval)
        return 1.0 - pattern_score  # Invertiere für bessere Lesbarkeit
    
    def detect_anomaly(self, features: Dict[str, float]) -> Tuple[bool, float, str]:
        """Erkennt Anomalien basierend auf Features."""
        anomaly_score = 0.0
        reasons = []
        
        # Überprüfe jeden Feature-Wert
        for feature_name, value in features.items():
            if feature_name in self.thresholds:
                threshold = self.thresholds[feature_name]
                
                # Berechne Abweichung vom Schwellenwert
                if threshold > 0:
                    deviation = abs(value - threshold) / threshold
                    if deviation > 0.5:  # 50% Abweichung
                        anomaly_score += deviation
                        reasons.append(f"{feature_name}: {value:.2f} vs {threshold:.2f}")
        
        # Normalisiere Score auf 0-1
        anomaly_score = min(1.0, anomaly_score / len(self.thresholds))
        
        # Entscheidung basierend auf Score
        is_anomaly = anomaly_score > 0.6  # 60% Schwellenwert
        
        return is_anomaly, anomaly_score, "; ".join(reasons)
    
    def update_model(self, features: Dict[str, float], is_attack: bool):
        """Aktualisiert das Modell basierend auf Feedback."""
        # Füge Features zur Historie hinzu
        self.feature_history.append({
            **features,
            'timestamp': datetime.now().timestamp(),
            'is_attack': is_attack
        })
        
        # Begrenze Historie
        if len(self.feature_history) > self.max_history:
            self.feature_history = self.feature_history[-self.max_history:]
        
        # Aktualisiere Schwellenwerte basierend auf Historie
        if len(self.feature_history) > 10:
            self._adaptive_threshold_update()
    
    def _adaptive_threshold_update(self):
        """Passt Schwellenwerte adaptiv an."""
        attack_features = [f for f in self.feature_history if f.get('is_attack', False)]
        normal_features = [f for f in self.feature_history if not f.get('is_attack', False)]
        
        if len(attack_features) < 5 or len(normal_features) < 5:
            return
        
        # Berechne neue Schwellenwerte
        for feature_name in self.thresholds.keys():
            if feature_name in attack_features[0]:
                # Schwellenwert zwischen normalem und angreifendem Verhalten
                normal_values = [f[feature_name] for f in normal_features]
                attack_values = [f[feature_name] for f in attack_features]
                
                if normal_values and attack_values:
                    normal_avg = statistics.mean(normal_values)
                    attack_avg = statistics.mean(attack_values)
                    
                    # Neuer Schwellenwert als Mittelwert
                    new_threshold = (normal_avg + attack_avg) / 2
                    
                    # Sanfte Aktualisierung
                    current = self.thresholds[feature_name]
                    self.thresholds[feature_name] = current + self.learning_rate * (new_threshold - current)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Gibt Informationen über das aktuelle Modell zurück."""
        return {
            'thresholds': self.thresholds,
            'history_size': len(self.feature_history),
            'learning_rate': self.learning_rate,
            'last_update': datetime.now().isoformat()
        }
    
    def save_model(self, filepath: str):
        """Speichert das Modell in eine Datei."""
        model_data = {
            'thresholds': self.thresholds,
            'learning_rate': self.learning_rate,
            'max_history': self.max_history,
            'last_update': datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(model_data, f, indent=2)
    
    def load_model(self, filepath: str):
        """Lädt ein gespeichertes Modell."""
        try:
            with open(filepath, 'r') as f:
                model_data = json.load(f)
            
            self.thresholds = model_data.get('thresholds', self.thresholds)
            self.learning_rate = model_data.get('learning_rate', self.learning_rate)
            self.max_history = model_data.get('max_history', self.max_history)
            
            return True
        except Exception as e:
            print(f"Fehler beim Laden des Modells: {e}")
            return False

class MLManager:
    """Verwaltet verschiedene ML-Implementierungen."""
    
    def __init__(self, config: dict):
        self.config = config
        self.ml_detector = None
        self.ml_available = False
        
        # Versuche, scikit-learn zu laden
        self._try_load_advanced_ml()
        
        # Fallback auf einfache ML
        if not self.ml_available:
            self.ml_detector = SimpleMLDetector(config)
            print("⚠️  Verwende ML-Fallback-System (einfache Anomalie-Erkennung)")
        else:
            print("✅ Erweiterte ML-Funktionalität verfügbar")
    
    def _try_load_advanced_ml(self):
        """Versucht, erweiterte ML-Bibliotheken zu laden."""
        try:
            import sklearn
            import numpy as np
            import pandas as pd
            
            # Erstelle erweiterten ML-Detektor
            from .ml_advanced import AdvancedMLDetector
            self.ml_detector = AdvancedMLDetector(self.config)
            self.ml_available = True
            
        except ImportError:
            self.ml_available = False
    
    def detect_anomaly(self, network_data: Dict[str, Any]) -> Tuple[bool, float, str]:
        """Erkennt Anomalien mit verfügbarer ML-Implementierung."""
        if self.ml_detector:
            features = self.ml_detector.extract_features(network_data)
            return self.ml_detector.detect_anomaly(features)
        
        return False, 0.0, "ML-System nicht verfügbar"
    
    def update_model(self, network_data: Dict[str, Any], is_attack: bool):
        """Aktualisiert das ML-Modell."""
        if self.ml_detector:
            features = self.ml_detector.extract_features(network_data)
            self.ml_detector.update_model(features, is_attack)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Gibt Modell-Informationen zurück."""
        if self.ml_detector:
            return self.ml_detector.get_model_info()
        return {'status': 'ML-System nicht verfügbar'}
