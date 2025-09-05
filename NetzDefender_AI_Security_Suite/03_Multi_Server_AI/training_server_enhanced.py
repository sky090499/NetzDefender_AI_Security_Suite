# 🛡️ NetzDefender AI - Enhanced Training Server mit intelligentem Datenfilter
# 🔒 Entwickelt von Cedric Lauterbach - 2025
# 🧠 Training-Server mit automatischer Datenfilterung und kontinuierlichem Lernen

import threading
import time
import json
from datetime import datetime
from intelligent_data_filter import IntelligentDataFilter, DataFilterAPI
import sqlite3
import os

class EnhancedTrainingServer:
    def __init__(self, config):
        self.config = config
        self.running = False
        self.learning_active = False
        
        # Intelligenter Datenfilter
        self.data_filter = IntelligentDataFilter(config)
        self.filter_api = DataFilterAPI(self.data_filter)
        
        # Training-Datenbank
        self.training_db = "training_data.db"
        self._init_training_database()
        
        # Learning-Statistiken
        self.learning_stats = {
            "total_data_received": 0,
            "data_accepted": 0,
            "data_rejected": 0,
            "models_trained": 0,
            "accuracy_improvements": []
        }
        
        # Daten-Queue für Training
        self.training_queue = []
        self.max_queue_size = config.get('max_training_queue', 1000)
        
        print("[TRAINING-SERVER] Enhanced Training Server initialisiert")
    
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
        
        # Tabelle für Modell-Performance
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS model_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_version TEXT,
                accuracy REAL,
                precision_score REAL,
                recall REAL,
                f1_score REAL,
                training_data_count INTEGER,
                training_duration REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_training_server(self):
        """Startet den Enhanced Training Server."""
        if self.running:
            return True, "Training Server läuft bereits"
        
        print("[TRAINING-SERVER] Starte Enhanced Training Server...")
        self.running = True
        
        # Starte verschiedene Service-Threads
        threads = [
            threading.Thread(target=self._data_ingestion_loop, daemon=True),
            threading.Thread(target=self._continuous_learning_loop, daemon=True),
            threading.Thread(target=self._model_optimization_loop, daemon=True),
            threading.Thread(target=self._statistics_update_loop, daemon=True)
        ]
        
        for thread in threads:
            thread.start()
        
        print("[TRAINING-SERVER] ✅ Alle Services gestartet")
        return True, "Enhanced Training Server erfolgreich gestartet"
    
    def _data_ingestion_loop(self):
        """Hauptschleife für Datenaufnahme und -filterung."""
        print("[DATA-INGESTION] Service gestartet")
        
        while self.running:
            try:
                # Simuliere eingehende Rohdaten (in echter Implementierung von Netzwerk-Monitor)
                raw_data = self._simulate_incoming_data()
                
                if raw_data:
                    self.learning_stats["total_data_received"] += 1
                    
                    # Filtere Daten durch intelligenten Filter
                    filter_result = self.filter_api.filter_data(raw_data)
                    
                    if filter_result["success"]:
                        # Daten akzeptiert - zur Training-Queue hinzufügen
                        self._add_to_training_queue(filter_result["data"])
                        self.learning_stats["data_accepted"] += 1
                        
                        print(f"[DATA-INGESTION] ✅ Daten akzeptiert (Qualität: {filter_result['quality_score']:.2f})")
                    else:
                        # Daten abgelehnt
                        self.learning_stats["data_rejected"] += 1
                        print(f"[DATA-INGESTION] ❌ Daten abgelehnt: {filter_result['message']}")
                
                time.sleep(10)  # Alle 10 Sekunden prüfen
                
            except Exception as e:
                print(f"[DATA-INGESTION] Fehler: {e}")
                time.sleep(30)
    
    def _simulate_incoming_data(self):
        """Simuliert eingehende Sicherheitsdaten (für Demo)."""
        import random
        
        # Verschiedene Arten von Testdaten
        test_scenarios = [
            # Echte Angriffe (hohe Qualität)
            {
                "timestamp": datetime.now().isoformat(),
                "source_ip": f"203.0.113.{random.randint(1, 254)}",
                "attack_type": "sql_injection",
                "severity": "high",
                "payload": "SELECT * FROM users WHERE id=1 UNION SELECT password FROM admin",
                "confidence": 0.95
            },
            # DDoS-Angriff
            {
                "timestamp": datetime.now().isoformat(),
                "source_ip": f"198.51.100.{random.randint(1, 254)}",
                "attack_type": "ddos",
                "severity": "critical",
                "payload": "HTTP flood attack with 10000 requests/sec",
                "confidence": 0.98
            },
            # False Positive (interne IP)
            {
                "timestamp": datetime.now().isoformat(),
                "source_ip": f"192.168.1.{random.randint(1, 254)}",
                "attack_type": "port_scan",
                "severity": "critical",  # Inkonsistent für interne IP
                "payload": "legitimate_request health_check",
                "confidence": 0.3
            },
            # Niedrige Qualität (unvollständige Daten)
            {
                "timestamp": datetime.now().isoformat(),
                "source_ip": "invalid_ip",
                "attack_type": "unknown",
                "severity": "",
                "payload": "",
                "confidence": 0.1
            }
        ]
        
        # Zufällig ein Szenario auswählen (oder None für keine Daten)
        if random.random() < 0.3:  # 30% Chance für neue Daten
            return random.choice(test_scenarios)
        
        return None
    
    def _add_to_training_queue(self, filtered_data):
        """Fügt gefilterte Daten zur Training-Queue hinzu."""
        if len(self.training_queue) >= self.max_queue_size:
            # Entferne älteste Daten wenn Queue voll
            self.training_queue.pop(0)
        
        self.training_queue.append(filtered_data)
        
        # Speichere in Datenbank
        self._store_training_data(filtered_data)
    
    def _store_training_data(self, data):
        """Speichert Trainingsdaten in Datenbank."""
        conn = sqlite3.connect(self.training_db)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO training_data 
                (data_hash, attack_type, source_ip, payload, features, labels, quality_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('metadata', {}).get('data_hash', ''),
                data.get('attack_type'),
                data.get('source_ip'),
                data.get('payload'),
                json.dumps(data.get('features', {})),
                json.dumps(data.get('labels', {})),
                data.get('quality_score'),
                datetime.now().isoformat()
            ))
            
            conn.commit()
        except Exception as e:
            print(f"[STORAGE] Fehler beim Speichern: {e}")
        finally:
            conn.close()
    
    def _continuous_learning_loop(self):
        """Kontinuierliche Lernschleife."""
        print("[LEARNING] Kontinuierliches Lernen gestartet")
        
        while self.running:
            try:
                if len(self.training_queue) >= 10:  # Mindestens 10 Datensätze für Training
                    print(f"[LEARNING] Starte Training mit {len(self.training_queue)} Datensätzen")
                    
                    success = self._train_model()
                    if success:
                        self.learning_stats["models_trained"] += 1
                        print("[LEARNING] ✅ Modell erfolgreich trainiert")
                    
                    # Warte 5 Minuten vor nächstem Training
                    time.sleep(300)
                else:
                    # Warte auf mehr Daten
                    time.sleep(60)
                    
            except Exception as e:
                print(f"[LEARNING] Fehler: {e}")
                time.sleep(120)
    
    def _train_model(self):
        """Trainiert KI-Modell mit gefilterten Daten."""
        training_start = time.time()
        
        try:
            # Hole Trainingsdaten aus Queue
            training_batch = self.training_queue.copy()
            
            # Simuliere ML-Training (in echter Implementierung würde hier echtes Training stattfinden)
            print("[LEARNING] 🧠 Trainiere KI-Modell...")
            
            # Feature-Extraktion
            features = []
            labels = []
            
            for data in training_batch:
                if 'features' in data and 'labels' in data:
                    features.append(data['features'])
                    labels.append(data['labels'])
            
            if len(features) < 5:
                print("[LEARNING] ⚠️ Zu wenige Features für Training")
                return False
            
            # Simuliere Training-Prozess
            time.sleep(2)  # Simuliere Training-Zeit
            
            # Berechne Performance-Metriken
            accuracy = min(0.95, 0.7 + (len(features) * 0.001))  # Simulierte Verbesserung
            precision = accuracy * 0.98
            recall = accuracy * 0.96
            f1_score = 2 * (precision * recall) / (precision + recall)
            
            # Speichere Modell-Performance
            self._save_model_performance({
                "model_version": f"v{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "accuracy": accuracy,
                "precision_score": precision,
                "recall": recall,
                "f1_score": f1_score,
                "training_data_count": len(features),
                "training_duration": time.time() - training_start
            })
            
            # Aktualisiere Statistiken
            if len(self.learning_stats["accuracy_improvements"]) > 0:
                improvement = accuracy - self.learning_stats["accuracy_improvements"][-1]
                self.learning_stats["accuracy_improvements"].append(accuracy)
                print(f"[LEARNING] 📈 Genauigkeit verbessert um {improvement:.3f} auf {accuracy:.3f}")
            else:
                self.learning_stats["accuracy_improvements"].append(accuracy)
            
            # Markiere Daten als verwendet
            self._mark_data_as_used(training_batch)
            
            # Leere Training-Queue
            self.training_queue.clear()
            
            return True
            
        except Exception as e:
            print(f"[LEARNING] Training-Fehler: {e}")
            return False
    
    def _save_model_performance(self, performance_data):
        """Speichert Modell-Performance in Datenbank."""
        conn = sqlite3.connect(self.training_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO model_performance 
            (model_version, accuracy, precision_score, recall, f1_score, training_data_count, training_duration)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            performance_data["model_version"],
            performance_data["accuracy"],
            performance_data["precision_score"],
            performance_data["recall"],
            performance_data["f1_score"],
            performance_data["training_data_count"],
            performance_data["training_duration"]
        ))
        
        conn.commit()
        conn.close()
    
    def _mark_data_as_used(self, training_batch):
        """Markiert Trainingsdaten als verwendet."""
        conn = sqlite3.connect(self.training_db)
        cursor = conn.cursor()
        
        for data in training_batch:
            data_hash = data.get('metadata', {}).get('data_hash', '')
            if data_hash:
                cursor.execute('''
                    UPDATE training_data 
                    SET used_for_training = 1, training_timestamp = ?
                    WHERE data_hash = ?
                ''', (datetime.now().isoformat(), data_hash))
        
        conn.commit()
        conn.close()
    
    def _model_optimization_loop(self):
        """Optimiert Modell-Parameter basierend auf Performance."""
        print("[OPTIMIZATION] Modell-Optimierung gestartet")
        
        while self.running:
            try:
                # Alle 30 Minuten Optimierung durchführen
                time.sleep(1800)
                
                print("[OPTIMIZATION] 🔧 Optimiere Modell-Parameter...")
                
                # Optimiere Datenfilter-Parameter
                self.data_filter.optimize_filter_parameters()
                
                # Analysiere Modell-Performance
                self._analyze_model_performance()
                
            except Exception as e:
                print(f"[OPTIMIZATION] Fehler: {e}")
                time.sleep(3600)  # 1 Stunde warten bei Fehler
    
    def _analyze_model_performance(self):
        """Analysiert Modell-Performance für Optimierungen."""
        conn = sqlite3.connect(self.training_db)
        cursor = conn.cursor()
        
        # Hole letzte 5 Modell-Performances
        cursor.execute('''
            SELECT accuracy, precision_score, recall, f1_score 
            FROM model_performance 
            ORDER BY created_at DESC 
            LIMIT 5
        ''')
        
        performances = cursor.fetchall()
        conn.close()
        
        if len(performances) >= 3:
            # Berechne Trend
            accuracies = [p[0] for p in performances]
            recent_avg = sum(accuracies[:3]) / 3
            older_avg = sum(accuracies[3:]) / len(accuracies[3:]) if len(accuracies) > 3 else recent_avg
            
            if recent_avg > older_avg:
                print(f"[OPTIMIZATION] 📈 Modell verbessert sich (Trend: +{recent_avg - older_avg:.3f})")
            else:
                print(f"[OPTIMIZATION] 📉 Modell-Performance stagniert (Trend: {recent_avg - older_avg:.3f})")
    
    def _statistics_update_loop(self):
        """Aktualisiert Statistiken regelmäßig."""
        while self.running:
            try:
                time.sleep(60)  # Jede Minute
                
                # Hole Filter-Statistiken
                filter_stats = self.data_filter.get_filter_statistics()
                
                # Kombiniere mit Learning-Statistiken
                combined_stats = {
                    **self.learning_stats,
                    "filter_stats": filter_stats,
                    "queue_size": len(self.training_queue),
                    "last_update": datetime.now().isoformat()
                }
                
                # Speichere Statistiken (für Dashboard/API)
                with open("training_server_stats.json", "w") as f:
                    json.dump(combined_stats, f, indent=2)
                
            except Exception as e:
                print(f"[STATISTICS] Fehler: {e}")
                time.sleep(300)
    
    def get_server_status(self):
        """Gibt aktuellen Server-Status zurück."""
        filter_stats = self.data_filter.get_filter_statistics()
        
        return {
            "running": self.running,
            "learning_active": self.learning_active,
            "queue_size": len(self.training_queue),
            "learning_stats": self.learning_stats,
            "filter_stats": filter_stats,
            "last_model_accuracy": self.learning_stats["accuracy_improvements"][-1] if self.learning_stats["accuracy_improvements"] else 0.0
        }
    
    def stop_training_server(self):
        """Stoppt den Training Server."""
        self.running = False
        self.learning_active = False
        return True, "Enhanced Training Server gestoppt"

# Beispiel-Nutzung
if __name__ == "__main__":
    config = {
        "learning_threshold": 0.7,
        "false_positive_threshold": 0.3,
        "max_training_queue": 1000
    }
    
    training_server = EnhancedTrainingServer(config)
    success, message = training_server.start_training_server()
    print(f"Training Server: {message}")
    
    # Lasse Server laufen
    try:
        while True:
            time.sleep(10)
            status = training_server.get_server_status()
            print(f"Status: Queue={status['queue_size']}, Akzeptiert={status['learning_stats']['data_accepted']}")
    except KeyboardInterrupt:
        training_server.stop_training_server()
        print("Training Server gestoppt")
