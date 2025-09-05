"""
Integrationstests für die erweiterte Incident Response API
"""
import pytest
import json
from fastapi.testclient import TestClient
from fastapi import FastAPI
from api.enhanced_incident_response import bp, init_app

# Erstelle eine Test-FastAPI-Anwendung
@pytest.fixture
def test_app():
    app = FastAPI()
    app.include_router(bp)
    return app

@pytest.fixture
def client(test_app):
    return TestClient(test_app)

def test_list_playbooks(client):
    """Testet das Auflisten von Playbooks"""
    response = client.get("/api/v2/playbooks")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert 'playbooks' in data
    assert isinstance(data['playbooks'], list)

def test_create_playbook(client):
    """Testet das Erstellen eines neuen Playbooks"""
    test_playbook = {
        "name": "Test Playbook API",
        "description": "Ein Test-Playbook für API-Tests",
        "version": "1.0",
        "severity_threshold": "high",
        "mitre_techniques": ["T1110"],
        "actions": [
            {
                "name": "Test Action",
                "description": "Eine Test-Aktion",
                "action_type": "mitigation",
                "parameters": {"param1": "value1"},
                "conditions": [{"condition": "test"}],
                "timeout": 60,
                "required_approval": False
            }
        ],
        "tags": ["test", "api"]
    }
    
    response = client.post("/api/v2/playbooks", json=test_playbook)
    assert response.status_code == 201
    data = response.json()
    assert 'playbook_id' in data
    assert data['message'] == 'Playbook erfolgreich erstellt'

def test_execute_playbook(client):
    """Testet die Ausführung eines Playbooks"""
    # Erstelle zunächst ein Test-Playbook
    test_playbook = {
        "name": "Test Execution Playbook",
        "description": "Playbook für Ausführungstests",
        "actions": [
            {
                "name": "Test Action",
                "description": "Eine Test-Aktion",
                "action_type": "mitigation",
                "parameters": {"test_param": "test_value"}
            }
        ]
    }
    
    create_response = client.post("/api/v2/playbooks", json=test_playbook)
    assert create_response.status_code == 201
    playbook_id = create_response.json()["playbook_id"]
    
    # Führe das Playbook aus
    execution_context = {"test": "context"}
    response = client.post(
        f"/api/v2/playbooks/{playbook_id}/execute",
        json=execution_context
    )
    
    assert response.status_code == 200
    data = response.json()
    assert 'execution_id' in data
    assert 'results' in data
    assert len(data['results']) == 1  # Eine Aktion sollte ausgeführt worden sein

def test_analyze_evidence(client, tmp_path):
    """Testet die Analyse eines forensischen Beweisstücks"""
    # Erstelle eine Testdatei
    test_file = tmp_path / "testfile.bin"
    test_file.write_bytes(b"Testdaten fuer die Forensik")
    
    with open(test_file, "rb") as f:
        response = client.post(
            "/api/v2/forensics/analyze",
            files={"file": ("testfile.bin", f, "application/octet-stream")},
            data={"evidence_type": "memory_dump"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert 'analysis' in data
    assert 'artifact' in data
    assert data['artifact']['name'] == "testfile.bin"
    assert 'threat_level' in data['analysis']

def test_collaboration_endpoints(client):
    """Testet die Kollaborations-Endpunkte"""
    test_incident_id = "test_incident_123"
    test_user = {
        "user_id": "test_user_123",
        "username": "testuser",
        "email": "test@example.com",
        "role": "analyst"
    }
    
    # Trete einem Incident bei
    join_response = client.post(f"/api/v2/collaboration/incidents/{test_incident_id}/join")
    assert join_response.status_code == 200
    
    # Sende eine Nachricht
    message_data = {
        "content": "Testnachricht",
        "message_type": "chat"
    }
    message_response = client.post(
        f"/api/v2/collaboration/incidents/{test_incident_id}/messages",
        json=message_data
    )
    assert message_response.status_code == 200
    
    # Hole die Nachrichten
    messages_response = client.get(
        f"/api/v2/collaboration/incidents/{test_incident_id}/messages"
    )
    assert messages_response.status_code == 200
    messages = messages_response.json()
    assert 'messages' in messages
    assert len(messages['messages']) > 0
    
    # Verlasse den Incident
    leave_response = client.post(f"/api/v2/collaboration/incidents/{test_incident_id}/leave")
    assert leave_response.status_code == 200
