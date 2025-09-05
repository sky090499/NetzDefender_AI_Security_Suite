"""
Unit-Tests für die Echtzeit-Zusammenarbeit
"""
import pytest
import asyncio
from datetime import datetime, timedelta
from core.collaboration import (
    collaboration_manager,
    User,
    UserRole,
    CollaborationRoom,
    ChatMessage,
    MessageType
)

@pytest.fixture
def test_user():
    """Erstellt einen Testbenutzer"""
    return User(
        user_id="test_user_123",
        username="testuser",
        email="test@example.com",
        role=UserRole.ANALYST
    )

@pytest.fixture
def test_incident_id():
    """Gibt eine Test-Incident-ID zurück"""
    return "inc_12345"

@pytest.fixture
async def setup_room(test_incident_id):
    """Richtet einen Chat-Raum für Tests ein"""
    room = await collaboration_manager.get_or_create_room(test_incident_id)
    return room

@pytest.mark.asyncio
async def test_room_creation(test_incident_id):
    """Testet die Erstellung eines Chat-Raums"""
    room = await collaboration_manager.get_or_create_room(test_incident_id)
    assert room is not None
    assert room.incident_id == test_incident_id

@pytest.mark.asyncio
async def test_add_and_retrieve_messages(setup_room, test_incident_id, test_user):
    """Testet das Hinzufügen und Abrufen von Nachrichten"""
    # Erstelle eine Testnachricht
    test_message = ChatMessage(
        incident_id=test_incident_id,
        user_id=test_user.user_id,
        content="Testnachricht",
        message_type=MessageType.CHAT
    )
    
    # Füge die Nachricht hinzu
    await setup_room.add_message(test_message)
    
    # Hole die Nachrichten
    messages = await setup_room.get_recent_messages()
    
    # Überprüfe das Ergebnis
    assert len(messages) >= 1
    assert messages[-1]['content'] == "Testnachricht"
    assert messages[-1]['user_id'] == test_user.user_id

@pytest.mark.asyncio
async def test_participant_management(setup_room, test_incident_id, test_user):
    """Testet das Hinzufügen und Entfernen von Teilnehmern"""
    # Füge einen Teilnehmer hinzu
    await setup_room.add_participant(test_user.user_id)
    
    # Überprüfe die Teilnehmerliste
    participants = await setup_room.get_participants()
    assert test_user.user_id in participants
    
    # Entferne den Teilnehmer
    await setup_room.remove_participant(test_user.user_id)
    
    # Überprüfe erneut die Teilnehmerliste
    participants = await setup_room.get_participants()
    assert test_user.user_id not in participants

@pytest.mark.asyncio
async def test_collaboration_manager(test_incident_id, test_user):
    """Testet die grundlegenden Funktionen des Collaboration Managers"""
    # Registriere den Benutzer
    await collaboration_manager.add_user(test_user)
    
    # Trete einem Raum bei
    await collaboration_manager.join_room(test_user.user_id, test_incident_id)
    
    # Überprüfe die Teilnehmer
    participants = await collaboration_manager.get_incident_participants(test_incident_id)
    assert any(p['user_id'] == test_user.user_id for p in participants)
    
    # Verlasse den Raum
    await collaboration_manager.leave_room(test_user.user_id, test_incident_id)
    
    # Überprüfe, ob der Benutzer den Raum verlassen hat
    participants = await collaboration_manager.get_incident_participants(test_incident_id)
    assert not any(p['user_id'] == test_user.user_id for p in participants)

@pytest.mark.asyncio
async def test_message_handler(test_incident_id, test_user):
    """Testet den Nachrichten-Handler"""
    received_messages = []
    
    # Definiere einen Test-Handler
    def test_handler(message):
        received_messages.append(message)
    
    # Registriere den Handler
    collaboration_manager.register_message_handler(test_handler)
    
    # Sende eine Testnachricht
    test_message = {
        'incident_id': test_incident_id,
        'user_id': test_user.user_id,
        'username': test_user.username,
        'content': 'Testnachricht',
        'message_type': 'chat'
    }
    
    await collaboration_manager.send_message(test_message)
    
    # Warte kurz, damit der Handler ausgeführt werden kann
    await asyncio.sleep(0.1)
    
    # Überprüfe, ob die Nachricht empfangen wurde
    assert len(received_messages) > 0
    assert received_messages[0]['content'] == 'Testnachricht'
