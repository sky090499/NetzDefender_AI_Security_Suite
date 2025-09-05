"""
Unit-Tests für die KI-gestützte forensische Analyse
"""
import pytest
import sys
from pathlib import Path
from datetime import datetime

# Füge das übergeordnete Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent.parent))
from core.ai_forensics import (
    AIForensicAnalyzer, 
    ForensicArtifact, 
    EvidenceType, 
    ThreatLevel,
    ForensicAnalysisResult
)

@pytest.fixture
def sample_memory_dump():
    """Erstellt ein Beispiel-Memory-Dump"""
    return ForensicArtifact(
        name="memory.dmp",
        evidence_type=EvidenceType.MEMORY_DUMP,
        source="test_machine",
        raw_data=b"Mock memory dump content"
    )

@pytest.fixture
def sample_disk_image():
    """Erstellt ein Beispiel-Festplattenabbild"""
    return ForensicArtifact(
        name="disk.img",
        evidence_type=EvidenceType.DISK_IMAGE,
        source="test_machine",
        raw_data=b"Mock disk image content"
    )

def test_artifact_creation(sample_memory_dump):
    """Testet die Erstellung eines forensischen Artefakts"""
    assert sample_memory_dump.name == "memory.dmp"
    assert sample_memory_dump.evidence_type == EvidenceType.MEMORY_DUMP
    assert sample_memory_dump.raw_data == b"Mock memory dump content"

def test_artifact_to_dict(sample_memory_dump):
    """Testet die Konvertierung in ein Dictionary"""
    artifact_dict = sample_memory_dump.to_dict()
    assert artifact_dict['name'] == "memory.dmp"
    assert artifact_dict['evidence_type'] == "memory_dump"
    assert artifact_dict['source'] == "test_machine"
    assert artifact_dict['has_raw_data'] is True

def test_analyze_memory_dump(sample_memory_dump):
    """Testet die Analyse eines Memory-Dumps"""
    analyzer = AIForensicAnalyzer()
    artifact_id = analyzer.add_artifact(sample_memory_dump)
    result = analyzer.analyze(artifact_id)
    
    assert result is not None
    assert result.artifact_id == artifact_id
    assert result.threat_level in [ThreatLevel.INFO, ThreatLevel.LOW, ThreatLevel.MEDIUM, ThreatLevel.HIGH, ThreatLevel.CRITICAL]
    assert 0.0 <= result.confidence <= 1.0

def test_analyze_disk_image(sample_disk_image):
    """Testet die Analyse eines Festplattenabbilds"""
    analyzer = AIForensicAnalyzer()
    artifact_id = analyzer.add_artifact(sample_disk_image)
    result = analyzer.analyze(artifact_id)
    
    assert result is not None
    assert result.artifact_id == artifact_id
    assert result.threat_level in [ThreatLevel.INFO, ThreatLevel.LOW, ThreatLevel.MEDIUM, ThreatLevel.HIGH, ThreatLevel.CRITICAL]

def test_correlate_artifacts(sample_memory_dump, sample_disk_image):
    """Testet die Korrelation mehrerer Artefakte"""
    analyzer = AIForensicAnalyzer()
    mem_id = analyzer.add_artifact(sample_memory_dump)
    disk_id = analyzer.add_artifact(sample_disk_image)
    
    # Analysiere beide Artefakte
    analyzer.analyze(mem_id)
    analyzer.analyze(disk_id)
    
    # Korreliere die Ergebnisse
    correlation = analyzer.correlate_results([mem_id, disk_id])
    assert 'artifact_count' in correlation
    assert 'result_count' in correlation
    assert correlation['artifact_count'] == 2
    assert correlation['result_count'] == 2
    assert 'related_artifacts' in correlation

def test_analysis_result_serialization():
    """Testet die Serialisierung eines Analyseergebnisses"""
    result = ForensicAnalysisResult(
        artifact_id="test123",
        analyzer_name="TestAnalyzer",
        threat_level=ThreatLevel.HIGH,
        confidence=0.9,
        indicators=[{"type": "test", "description": "Test indicator"}],
        summary="Test summary",
        details={"key": "value"}
    )
    
    result_dict = result.to_dict()
    assert result_dict['artifact_id'] == "test123"
    assert result_dict['analyzer_name'] == "TestAnalyzer"
    assert result_dict['threat_level'] == "high"
    assert result_dict['confidence'] == 0.9
    assert len(result_dict['indicators']) == 1
    assert 'result_id' in result_dict
    assert 'timestamp' in result_dict
    assert result_dict['summary'] == "Test summary"
