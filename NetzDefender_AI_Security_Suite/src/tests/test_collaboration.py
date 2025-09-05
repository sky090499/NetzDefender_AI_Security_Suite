"""
Unit-Tests für die Echtzeit-Zusammenarbeit
"""
import pytest
import sys
import asyncio
from pathlib import Path
from datetime import datetime, timedelta

# Füge das übergeordnete Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent.parent))
from core.collaboration import (
    User,
    UserRole,
    CollaborationRoom,
    ChatMessage,
    MessageType,
    CollaborationManager
)

# Erstelle eine neue Instanz des CollaborationManagers für Tests
test_manager = CollaborationManager()

@pytest.fixture
def test_user():
    """Erstellt einen Testbenutzer"""
    return User(
        user_id="test_user_123",
        name="Test User",
        email="test@example.com",
        role=UserRole.ANALYST
    )

@pytest.fixture
def test_incident_id():
    """Gibt eine Test-Incident-ID zurück"""
    return "inc_12345"

@pytest.fixture
async def setup_room(test_incident_id, test_user):
    """Richtet einen Chat-Raum für Tests ein"""
    await test_manager.register_user(test_user)
    room = await test_manager.create_room(
        f"Incident {test_incident_id}",
        test_user.user_id
    )
    return room

@pytest.mark.asyncio
async def test_room_creation(test_incident_id, test_user):
    """Testet die Erstellung eines Chat-Raums"""
    # Registriere den Benutzer
    await test_manager.register_user(test_user)
    
    # Erstelle einen neuen Raum
    room = await test_manager.create_room(
        f"Incident {test_incident_id}", 
        test_user.user_id
    )
    
    assert room is not None
    assert room.name == f"Incident {test_incident_id}"
    assert room.created_by == test_user.user_id

@pytest.mark.asyncio
async def test_add_and_retrieve_messages(test_incident_id, test_user):
    """Testet das Hinzufügen und Abrufen von Nachrichten"""
    # Registriere den Benutzer
    await test_manager.register_user(test_user)
    
    # Erstelle einen neuen Raum
    room = await test_manager.create_room(
        f"Incident {test_incident_id}", 
        test_user.user_id
    )
    
    # Sende eine Nachricht
    await test_manager.send_message(
        room_id=room.room_id,
        user_id=test_user.user_id,
        content="Testnachricht",
        message_type=MessageType.TEXT
    )
    
    # Hole die Nachrichten
    messages = await test_manager.get_room(room.room_id).get_recent_messages()
    
    # Überprüfe das Ergebnis
    assert len(messages) >= 1
    assert messages[-1]['content'] == "Testnachricht"
    assert messages[-1]['user_id'] == test_user.user_id

@pytest.mark.asyncio
async def test_participant_management(test_incident_id, test_user):
    """Testet das Hinzufügen und Entfernen von Teilnehmern"""
    # Registriere den Benutzer
    await test_manager.register_user(test_user)
    
    # Erstelle einen neuen Raum
    room = await test_manager.create_room(
        f"Incident {test_incident_id}", 
        test_user.user_id
    )
    
    # Füge den Benutzer zum Raum hinzu
    await test_manager.join_room(room.room_id, test_user.user_id)
    
    # Überprüfe die Teilnehmerliste
    members = test_manager.get_room_members(room.room_id)
    assert any(member['user_id'] == test_user.user_id for member in members)
    
    # Entferne den Benutzer aus dem Raum
    await test_manager.leave_room(room.room_id, test_user.user_id)
    
    # Überprüfe erneut die Teilnehmerliste
    members = test_manager.get_room_members(room.room_id)
    assert not any(member['user_id'] == test_user.user_id for member in members)

@pytest.mark.asyncio
async def test_collaboration_manager(test_incident_id, test_user):
    """Testet die grundlegenden Funktionen des Collaboration Managers"""
    # Registriere den Benutzer
    await test_manager.register_user(test_user)
    
    # Erstelle einen neuen Raum
    room = await test_manager.create_room(
        f"Incident {test_incident_id}", 
        test_user.user_id
    )
    
    # Trete dem Raum bei
    await test_manager.join_room(room.room_id, test_user.user_id)
    
    # Überprüfe die Teilnehmer
    members = test_manager.get_room_members(room.room_id)
    assert any(member['user_id'] == test_user.user_id for member in members)
    
    # Verlasse den Raum
    await test_manager.leave_room(room.room_id, test_user.user_id)
    
    # Überprüfe erneut die Teilnehmer
    members = test_manager.get_room_members(room.room_id)
    assert not any(member['user_id'] == test_user.user_id for member in members)

@pytest.mark.asyncio
async def test_message_handler(test_incident_id, test_user):
    """Testet den Nachrichten-Handler"""
    # Registriere den Benutzer
    await test_manager.register_user(test_user)
    
    # Erstelle einen neuen Raum
    room = await test_manager.create_room(
        f"Incident {test_incident_id}", 
        test_user.user_id
    )
    
    # Erstelle einen Message-Handler
    received_messages = []
    
    async def message_handler(message):
        received_messages.append(message)
    
    # Registriere den Handler
    room.register_handler(message_handler)
    
    # Sende eine Nachricht
    await test_manager.send_message(
        room_id=room.room_id,
        user_id=test_user.user_id,
        content="Testnachricht",
        message_type=MessageType.TEXT
    )
    
    # Warte kurz, damit der Handler ausgeführt werden kann
    await asyncio.sleep(0.1)
    
    # Überprüfe, ob die Nachricht empfangen wurde
    assert len(received_messages) == 1
    assert received_messages[0].content == "Testnachricht"
    
    # Aufräumen
    room.unregister_handler(message_handler)
