"""
Unit-Tests für die KI-gestützte forensische Analyse
"""
import pytest
from datetime import datetime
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
        content=b"Mock memory dump content",
        content_type="application/octet-stream"
    )

@pytest.fixture
def sample_disk_image():
    """Erstellt ein Beispiel-Festplattenabbild"""
    return ForensicArtifact(
        name="disk.img",
        evidence_type=EvidenceType.DISK_IMAGE,
        source="test_machine",
        content=b"Mock disk image content",
        content_type="application/octet-stream"
    )

def test_artifact_creation(sample_memory_dump):
    """Testet die Erstellung eines forensischen Artefakts"""
    assert sample_memory_dump.name == "memory.dmp"
    assert sample_memory_dump.evidence_type == EvidenceType.MEMORY_DUMP
    assert len(sample_memory_dump.hash_value) == 64  # SHA-256 Länge

def test_artifact_to_dict(sample_memory_dump):
    """Testet die Konvertierung in ein Dictionary"""
    artifact_dict = sample_memory_dump.to_dict()
    assert artifact_dict['name'] == "memory.dmp"
    assert artifact_dict['evidence_type'] == "memory_dump"
    assert 'hash_value' in artifact_dict

def test_analyze_memory_dump(sample_memory_dump):
    """Testet die Analyse eines Memory-Dumps"""
    analyzer = AIForensicAnalyzer()
    result = analyzer.analyze_artifact(sample_memory_dump)
    
    assert isinstance(result, ForensicAnalysisResult)
    assert result.artifact_id == sample_memory_dump.artifact_id
    assert result.threat_level in [ThreatLevel.BENIGN, ThreatLevel.SUSPICIOUS, 
                                 ThreatLevel.MALICIOUS, ThreatLevel.CRITICAL]
    assert 0.0 <= result.confidence <= 1.0

def test_analyze_disk_image(sample_disk_image):
    """Testet die Analyse eines Festplattenabbilds"""
    analyzer = AIForensicAnalyzer()
    result = analyzer.analyze_artifact(sample_disk_image)
    
    assert isinstance(result, ForensicAnalysisResult)
    assert result.artifact_id == sample_disk_image.artifact_id

def test_correlate_artifacts(sample_memory_dump, sample_disk_image):
    """Testet die Korrelation mehrerer Artefakte"""
    analyzer = AIForensicAnalyzer()
    correlation = analyzer.correlate_artifacts([sample_memory_dump, sample_disk_image])
    
    assert 'correlation_id' in correlation
    assert correlation['artifacts_analyzed'] == 2
    assert 'overall_threat' in correlation
    assert 'threat_score' in correlation
    assert isinstance(correlation['threat_score'], float)
    assert 0.0 <= correlation['threat_score'] <= 3.0  # Max. ThreatLevel ist 3 (CRITICAL)

def test_analysis_result_serialization():
    """Testet die Serialisierung eines Analyseergebnisses"""
    result = ForensicAnalysisResult(
        artifact_id="test123",
        threat_level=ThreatLevel.MALICIOUS,
        confidence=0.92,
        indicators=[{"type": "process", "name": "malware.exe"}],
        findings="Malicious activity detected"
    )
    
    result_dict = result.to_dict()
    assert result_dict['artifact_id'] == "test123"
    assert result_dict['threat_level'] == "MALICIOUS"
    assert result_dict['confidence'] == 0.92
    assert len(result_dict['indicators']) == 1
    assert result_dict['findings'] == "Malicious activity detected"
