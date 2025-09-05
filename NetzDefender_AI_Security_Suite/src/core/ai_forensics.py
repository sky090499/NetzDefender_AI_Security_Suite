"""
KI-gestützte forensische Analyse für die Incident Response
"""
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import uuid

class EvidenceType(Enum):
    """Verschiedene Arten von forensischen Beweismitteln"""
    MEMORY_DUMP = "memory_dump"
    DISK_IMAGE = "disk_image"
    NETWORK_CAPTURE = "network_capture"
    LOG_FILE = "log_file"
    REGISTRY = "registry"
    PROCESS_MEMORY = "process_memory"
    OTHER = "other"

class ThreatLevel(Enum):
    """Bedrohungsstufen für die Bewertung von Beweismitteln"""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class ForensicArtifact:
    """Ein einzelnes forensisches Beweisstück"""
    name: str
    evidence_type: EvidenceType
    source: str
    artifact_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    collected_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    raw_data: Optional[bytes] = None
    
    def to_dict(self) -> Dict:
        """Konvertiert das Beweisstück in ein Dictionary"""
        return {
            'artifact_id': self.artifact_id,
            'name': self.name,
            'evidence_type': self.evidence_type.value,
            'source': self.source,
            'collected_at': self.collected_at.isoformat(),
            'metadata': self.metadata,
            'has_raw_data': self.raw_data is not None
        }

@dataclass
class ForensicAnalysisResult:
    """Ergebnis einer forensischen Analyse"""
    artifact_id: str
    analyzer_name: str
    result_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    threat_level: ThreatLevel = ThreatLevel.INFO
    confidence: float = 0.0  # 0.0 bis 1.0
    indicators: List[Dict] = field(default_factory=list)
    summary: str = ""
    details: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Konvertiert das Analyseergebnis in ein Dictionary"""
        return {
            'result_id': self.result_id,
            'artifact_id': self.artifact_id,
            'analyzer_name': self.analyzer_name,
            'timestamp': self.timestamp.isoformat(),
            'threat_level': self.threat_level.value,
            'confidence': self.confidence,
            'indicators': self.indicators,
            'summary': self.summary,
            'details': self.details
        }

class AIForensicAnalyzer:
    """Hauptklasse für die KI-gestützte forensische Analyse"""
    
    def __init__(self, model_path: str = None):
        """Initialisiert den Analyzer mit optionalem Pfad zu einem trainierten Modell"""
        self.model_path = model_path
        self.artifacts: Dict[str, ForensicArtifact] = {}
        self.results: Dict[str, ForensicAnalysisResult] = {}
    
    def add_artifact(self, artifact: ForensicArtifact) -> str:
        """Fügt ein Beweisstück zur Analyse hinzu"""
        self.artifacts[artifact.artifact_id] = artifact
        return artifact.artifact_id
    
    def analyze(self, artifact_id: str) -> ForensicAnalysisResult:
        """Analysiert ein Beweisstück und gibt das Ergebnis zurück"""
        if artifact_id not in self.artifacts:
            raise ValueError(f"Kein Beweisstück mit der ID {artifact_id} gefunden")
        
        artifact = self.artifacts[artifact_id]
        result = self._analyze_artifact(artifact)
        self.results[result.result_id] = result
        return result
    
    def analyze_all(self) -> List[ForensicAnalysisResult]:
        """Analysiert alle hinzugefügten Beweisstücke"""
        results = []
        for artifact_id in list(self.artifacts.keys()):
            try:
                result = self.analyze(artifact_id)
                results.append(result)
            except Exception as e:
                # Fehler protokollieren, aber mit der nächsten Analyse fortfahren
                print(f"Fehler bei der Analyse von {artifact_id}: {str(e)}")
        return results
    
    def correlate_results(self, artifact_ids: List[str] = None) -> Dict:
        """Korreliert die Ergebnisse mehrerer Analysen"""
        if artifact_ids is None:
            artifact_ids = list(self.artifacts.keys())
        
        # Sammle relevante Ergebnisse
        relevant_results = [
            r for r in self.results.values() 
            if r.artifact_id in artifact_ids
        ]
        
        # Bestimme die höchste Bedrohungsstufe
        max_threat = max(
            (r.threat_level for r in relevant_results),
            key=lambda x: list(ThreatLevel).index(x),
            default=ThreatLevel.INFO
        )
        
        # Zähle die Indikatoren
        indicator_count = sum(len(r.indicators) for r in relevant_results)
        
        return {
            'artifact_count': len(artifact_ids),
            'result_count': len(relevant_results),
            'highest_threat_level': max_threat.value,
            'indicator_count': indicator_count,
            'related_artifacts': [
                {
                    'artifact_id': r.artifact_id,
                    'threat_level': r.threat_level.value,
                    'indicator_count': len(r.indicators)
                }
                for r in relevant_results
            ]
        }
    
    def _analyze_artifact(self, artifact: ForensicArtifact) -> ForensicAnalysisResult:
        """Interne Methode zur Analyse eines einzelnen Beweisstücks"""
        # Hier würde die eigentliche Analyse mit KI/ML stattfinden
        # Dies ist eine vereinfachte Implementierung für Testzwecke
        
        result = ForensicAnalysisResult(
            artifact_id=artifact.artifact_id,
            analyzer_name=self.__class__.__name__,
            summary=f"Automatisierte Analyse von {artifact.name}",
            details={
                'evidence_type': artifact.evidence_type.value,
                'source': artifact.source,
                'analysis_method': 'simulated_ml_analysis'
            }
        )
        
        # Simuliere die Analyse basierend auf dem Beweistyp
        if artifact.evidence_type == EvidenceType.MEMORY_DUMP:
            result.threat_level = ThreatLevel.MEDIUM
            result.confidence = 0.75
            result.indicators = [
                {'type': 'suspicious_process', 'description': 'Verdächtiger Prozess gefunden'},
                {'type': 'injected_code', 'description': 'Code-Injection erkannt'}
            ]
            result.summary = "Verdächtige Aktivitäten im Speicherabbild gefunden"
            
        elif artifact.evidence_type == EvidenceType.DISK_IMAGE:
            result.threat_level = ThreatLevel.LOW
            result.confidence = 0.6
            result.indicators = [
                {'type': 'suspicious_file', 'description': 'Verdächtige Datei gefunden'}
            ]
            result.summary = "Verdächtige Dateien auf dem Datenträger gefunden"
            
        elif artifact.evidence_type == EvidenceType.NETWORK_CAPTURE:
            result.threat_level = ThreatLevel.HIGH
            result.confidence = 0.85
            result.indicators = [
                {'type': 'c2_communication', 'description': 'Verdächtige Kommunikation mit C2-Server'},
                {'type': 'data_exfiltration', 'description': 'Möglicher Datenabfluss erkannt'}
            ]
            result.summary = "Verdächtige Netzwerkaktivität erkannt"
            
        else:
            result.threat_level = ThreatLevel.INFO
            result.confidence = 0.5
            result.summary = f"Keine verdächtigen Aktivitäten in {artifact.name} gefunden"
        
        return result
    
    def save_results(self, file_path: str) -> None:
        """Speichert die Analyseergebnisse in einer Datei"""
        output = {
            'timestamp': datetime.utcnow().isoformat(),
            'artifacts': [a.to_dict() for a in self.artifacts.values()],
            'results': [r.to_dict() for r in self.results.values()]
        }
        
        with open(file_path, 'w') as f:
            json.dump(output, f, indent=2)
    
    @classmethod
    def load_results(cls, file_path: str) -> 'AIForensicAnalyzer':
        """Lädt gespeicherte Analyseergebnisse aus einer Datei"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        analyzer = cls()
        
        # Artefakte wiederherstellen
        for artifact_data in data.get('artifacts', []):
            artifact = ForensicArtifact(
                artifact_id=artifact_data.get('artifact_id', str(uuid.uuid4())),
                name=artifact_data['name'],
                evidence_type=EvidenceType(artifact_data['evidence_type']),
                source=artifact_data['source'],
                collected_at=datetime.fromisoformat(artifact_data['collected_at']),
                metadata=artifact_data.get('metadata', {})
            )
            analyzer.artifacts[artifact.artifact_id] = artifact
        
        # Ergebnisse wiederherstellen
        for result_data in data.get('results', []):
            result = ForensicAnalysisResult(
                result_id=result_data.get('result_id', str(uuid.uuid4())),
                artifact_id=result_data['artifact_id'],
                analyzer_name=result_data['analyzer_name'],
                timestamp=datetime.fromisoformat(result_data['timestamp']),
                threat_level=ThreatLevel(result_data['threat_level']),
                confidence=result_data['confidence'],
                indicators=result_data.get('indicators', []),
                summary=result_data.get('summary', ''),
                details=result_data.get('details', {})
            )
            analyzer.results[result.result_id] = result
        
        return analyzer
