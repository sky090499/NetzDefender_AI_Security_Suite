#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Trainingsskript für das Verhaltensanalyse-Modell

Dieses Skript trainiert das Machine-Learning-Modell für die Verhaltensanalyse
und speichert es in der Datei models/behavioral_model.joblib.
"""

import os
import sys
import json
import logging
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

# Konfiguration
CONFIG = {
    'random_state': 42,
    'test_size': 0.2,
    'n_estimators': 100,
    'contamination': 0.1,  # Erwarteter Anteil von Anomalien in den Daten
    'output_dir': Path('models'),
    'model_filename': 'behavioral_model.joblib',
    'scaler_filename': 'behavioral_scaler.joblib',
    'features': [
        'cpu_usage',
        'memory_usage',
        'network_connections',
        'file_operations',
        'process_count',
        'disk_io',
        'network_throughput',
        'user_sessions'
    ]
}

# Logging konfigurieren
def setup_logging():
    """Konfiguriert das Logging für das Trainingsskript."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('training.log')
        ]
    )
    return logging.getLogger('train_behavioral_model')

logger = setup_logging()

def generate_training_data(n_samples=10000):
    """
    Generiert synthetische Trainingsdaten.
    
    In einer Produktionsumgebung würden hier echte Verhaltensdaten verwendet werden.
    
    Args:
        n_samples: Anzahl der zu generierenden Beispiele
        
    Returns:
        DataFrame mit Trainingsdaten
    """
    logger.info(f"Generiere {n_samples} synthetische Trainingsbeispiele...")
    
    # Zufallsgenerator für reproduzierbare Ergebnisse
    rng = np.random.RandomState(CONFIG['random_state'])
    
    # Normale Verhaltensmuster (80% der Daten)
    n_normal = int(n_samples * 0.8)
    
    data = {
        'cpu_usage': np.concatenate([
            rng.normal(30, 10, n_normal),  # Normal
            rng.uniform(90, 100, n_samples - n_normal)  # Anomalien
        ]),
        'memory_usage': np.concatenate([
            rng.normal(40, 15, n_normal),
            rng.uniform(90, 100, n_samples - n_normal)
        ]),
        'network_connections': np.concatenate([
            rng.poisson(5, n_normal),
            rng.poisson(50, n_samples - n_normal)
        ]),
        'file_operations': np.concatenate([
            rng.poisson(10, n_normal),
            rng.poisson(100, n_samples - n_normal)
        ]),
        'process_count': np.concatenate([
            rng.normal(50, 10, n_normal).clip(10, 100).astype(int),
            rng.randint(150, 300, n_samples - n_normal)
        ]),
        'disk_io': np.concatenate([
            rng.normal(20, 5, n_normal).clip(0, 100),
            rng.uniform(90, 100, n_samples - n_normal)
        ]),
        'network_throughput': np.concatenate([
            rng.normal(30, 10, n_normal).clip(0, 100),
            rng.uniform(90, 100, n_samples - n_normal)
        ]),
        'user_sessions': np.concatenate([
            rng.poisson(3, n_normal),
            rng.poisson(20, n_samples - n_normal)
        ]),
        'is_anomaly': np.concatenate([
            np.zeros(n_normal, dtype=bool),
            np.ones(n_samples - n_normal, dtype=bool)
        ])
    }
    
    df = pd.DataFrame(data)
    logger.info(f"Daten generiert: {len(df)} Beispiele ({n_normal} normal, {n_samples - n_normal} Anomalien)")
    return df

def train_model(X, y=None):
    """
    Trainiert das Anomalie-Erkennungsmodell.
    
    Args:
        X: Trainingsdaten
        y: Labels (optional, wird für Isolation Forest nicht benötigt)
        
    Returns:
        Tuple (modell, scaler)
    """
    logger.info("Beginne mit dem Training des Modells...")
    
    # Features skalieren
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Modell initialisieren und trainieren
    model = IsolationForest(
        n_estimators=CONFIG['n_estimators'],
        contamination=CONFIG['contamination'],
        random_state=CONFIG['random_state'],
        n_jobs=-1
    )
    
    model.fit(X_scaled)
    logger.info("Modelltraining abgeschlossen")
    
    return model, scaler

def save_model(model, scaler, output_dir=None):
    """
    Speichert das trainierte Modell und den Scaler.
    
    Args:
        model: Das trainierte Modell
        scaler: Der trainierte Scaler
        output_dir: Ausgabeverzeichnis (optional)
    """
    if output_dir is None:
        output_dir = CONFIG['output_dir']
    
    # Erstelle das Ausgabeverzeichnis, falls es nicht existiert
    os.makedirs(output_dir, exist_ok=True)
    
    # Pfade für die Modell- und Scaler-Dateien
    model_path = output_dir / CONFIG['model_filename']
    scaler_path = output_dir / CONFIG['scaler_filename']
    
    # Speichere Modell und Scaler
    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)
    
    logger.info(f"Modell gespeichert unter: {model_path}")
    logger.info(f"Scaler gespeichert unter: {scaler_path}")
    
    return model_path, scaler_path

def evaluate_model(model, X, y_true):
    """
    Bewertet die Leistung des Modells.
    
    Args:
        model: Das trainierte Modell
        X: Testdaten
        y_true: Echte Labels (1 für Anomalie, 0 für normal)
        
    Returns:
        Dictionary mit Metriken
    """
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score,
        f1_score, confusion_matrix, classification_report
    )
    
    # Vorhersagen machen
    y_pred = model.predict(X)
    
    # Vorhersagen von (-1, 1) zu (1, 0) umwandeln
    y_pred_binary = (y_pred == -1).astype(int)
    
    # Metriken berechnen
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred_binary),
        'precision': precision_score(y_true, y_pred_binary, zero_division=0),
        'recall': recall_score(y_true, y_pred_binary, zero_division=0),
        'f1': f1_score(y_true, y_pred_binary, zero_division=0),
        'confusion_matrix': confusion_matrix(y_true, y_pred_binary).tolist(),
        'classification_report': classification_report(y_true, y_pred_binary, output_dict=True)
    }
    
    # Metriken ausgeben
    logger.info("\nModellbewertung:")
    logger.info(f"Genauigkeit (Accuracy): {metrics['accuracy']:.4f}")
    logger.info(f"Präzision (Precision): {metrics['precision']:.4f}")
    logger.info(f"Trefferquote (Recall): {metrics['recall']:.4f}")
    logger.info(f"F1-Score: {metrics['f1']:.4f}")
    logger.info(f"Konfusionsmatrix:\n{metrics['confusion_matrix']}")
    
    return metrics

def main():
    """Hauptfunktion des Trainingsskripts."""
    try:
        logger.info("=== Starte Training des Verhaltensanalyse-Modells ===")
        
        # 1. Trainingsdaten generieren
        df = generate_training_data()
        
        # 2. Features und Labels vorbereiten
        X = df[CONFIG['features']]
        y = df['is_anomaly'].astype(int)
        
        # 3. Modell trainieren
        model, scaler = train_model(X, y)
        
        # 4. Modell bewerten (auf den Trainingsdaten als Beispiel)
        X_scaled = scaler.transform(X)
        metrics = evaluate_model(model, X_scaled, y)
        
        # 5. Modell speichern
        model_path, scaler_path = save_model(model, scaler)
        
        # 6. Metadaten speichern
        metadata = {
            'training_date': datetime.now().isoformat(),
            'model_type': 'IsolationForest',
            'n_samples': len(df),
            'features': CONFIG['features'],
            'metrics': metrics,
            'model_path': str(model_path),
            'scaler_path': str(scaler_path)
        }
        
        metadata_path = CONFIG['output_dir'] / 'behavioral_model_metadata.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Metadaten gespeichert unter: {metadata_path}")
        logger.info("=== Training erfolgreich abgeschlossen ===")
        
        return 0
        
    except Exception as e:
        logger.error(f"Fehler während des Trainings: {str(e)}", exc_info=True)
        return 1

if __name__ == "__main__":
    sys.exit(main())
