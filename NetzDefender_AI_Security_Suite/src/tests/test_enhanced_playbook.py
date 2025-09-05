"""
Unit-Tests für die erweiterte Playbook-Funktionalität
"""
import pytest
import sys
from pathlib import Path
from datetime import datetime

# Füge das übergeordnete Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent.parent))
from core.enhanced_playbook import Playbook, PlaybookAction, PlaybookActionType, PlaybookManager

@pytest.fixture
def sample_action():
    return PlaybookAction(
        name="Test Action",
        description="Eine Test-Aktion",
        action_type=PlaybookActionType.MITIGATION,
        parameters={"param1": "value1"},
        conditions=[{"condition": "test"}],
        timeout=60,
        required_approval=False
    )

@pytest.fixture
def sample_playbook(sample_action):
    return Playbook(
        name="Test Playbook",
        description="Ein Test-Playbook",
        version="1.0",
        severity_threshold="high",
        mitre_techniques=["T1110", "T1059"],
        actions=[sample_action],
        tags=["test", "mitre"]
    )

def test_playbook_creation(sample_playbook):
    """Testet die Erstellung eines Playbooks"""
    assert sample_playbook.name == "Test Playbook"
    assert sample_playbook.severity_threshold == "high"
    assert len(sample_playbook.actions) == 1
    assert sample_playbook.enabled is True

def test_playbook_validation(sample_playbook):
    """Testet die Validierung von Playbooks"""
    assert sample_playbook.validate() is True
    
    # Ungültiges Playbook ohne Aktionen
    invalid_playbook = Playbook(name="Invalid", description="No actions")
    assert invalid_playbook.validate() is False

def test_playbook_to_dict(sample_playbook):
    """Testet die Konvertierung eines Playbooks in ein Dictionary"""
    playbook_dict = sample_playbook.to_dict()
    assert playbook_dict['name'] == "Test Playbook"
    assert len(playbook_dict['actions']) == 1
    assert playbook_dict['actions'][0]['name'] == "Test Action"

def test_playbook_action_execution(sample_playbook):
    """Testet die Ausführung einer Playbook-Aktion"""
    action = sample_playbook.actions[0]
    context = {"test": "value"}
    
    # Hier würde normalerweise die eigentliche Ausführungslogik getestet werden
    # Dies ist ein Platzhalter-Test
    assert action.name == "Test Action"
    assert action.parameters["param1"] == "value1"

def test_playbook_manager():
    """Testet den Playbook-Manager"""
    manager = PlaybookManager()
    playbook = Playbook(
        name="Manager Test",
        description="Test für den Playbook-Manager",
        actions=[PlaybookAction("Test", "Test", PlaybookActionType.MITIGATION, {})],
        tags=["test", "manager"]
    )
    
    assert manager.save_playbook(playbook) is True
    assert playbook.playbook_id in manager.playbooks
    
    retrieved = manager.get_playbook(playbook.playbook_id)
    assert retrieved.name == "Manager Test"
    
    # Teste die Suche nach Tags
    results = manager.find_playbooks(tag="test")
    assert len(results) == 1
    assert results[0].playbook_id == playbook.playbook_id
