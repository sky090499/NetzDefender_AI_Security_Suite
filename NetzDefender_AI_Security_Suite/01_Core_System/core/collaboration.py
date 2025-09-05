"""
👥 Echtzeit-Zusammenarbeit für Incident Response Teams
"""
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import json
import uuid
from enum import Enum
from typing import Callable

class MessageType(Enum):
    CHAT = "chat"
    INCIDENT_UPDATE = "incident_update"
    STATUS_CHANGE = "status_change"
    EVIDENCE_ADDED = "evidence_added"
    PLAYBOOK_EXECUTED = "playbook_executed"
    SYSTEM = "system"

class UserRole(Enum):
    ANALYST = "analyst"
    MANAGER = "manager"
    ADMIN = "admin"
    READ_ONLY = "read_only"

@dataclass
class User:
    """Ein Benutzer im Kollaborationssystem"""
    user_id: str
    username: str
    email: str
    role: UserRole
    active_incidents: Set[str] = field(default_factory=set)
    last_seen: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'role': self.role.value,
            'active_incidents': list(self.active_incidents),
            'last_seen': self.last_seen.isoformat(),
            'is_online': (datetime.utcnow() - self.last_seen).total_seconds() < 300  # 5 Minuten offline
        }

@dataclass
class ChatMessage:
    """Eine Chat-Nachricht im Kollaborationssystem"""
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    incident_id: str
    user_id: str
    content: str
    message_type: MessageType = MessageType.CHAT
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'message_id': self.message_id,
            'incident_id': self.incident_id,
            'user_id': self.user_id,
            'content': self.content,
            'message_type': self.message_type.value,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }

class CollaborationRoom:
    """Ein Raum für die Zusammenarbeit an einem Incident"""
    
    def __init__(self, incident_id: str):
        self.incident_id = incident_id
        self.messages: List[ChatMessage] = []
        self.participants: Set[str] = set()  # user_ids
        self.lock = asyncio.Lock()
    
    async def add_message(self, message: ChatMessage) -> None:
        """Fügt eine Nachricht zum Raum hinzu"""
        async with self.lock:
            self.messages.append(message)
    
    async def get_recent_messages(self, limit: int = 100) -> List[Dict]:
        """Holt die neuesten Nachrichten"""
        async with self.lock:
            return [msg.to_dict() for msg in self.messages[-limit:]]
    
    async def add_participant(self, user_id: str) -> None:
        """Fügt einen Teilnehmer hinzu"""
        async with self.lock:
            self.participants.add(user_id)
    
    async def remove_participant(self, user_id: str) -> None:
        """Entfernt einen Teilnehmer"""
        async with self.lock:
            self.participants.discard(user_id)
    
    async def get_participants(self) -> List[str]:
        """Gibt die aktuellen Teilnehmer zurück"""
        async with self.lock:
            return list(self.participants)

class CollaborationManager:
    """Verwaltet die Echtzeit-Zusammenarbeit zwischen Teammitgliedern"""
    
    def __init__(self):
        self.rooms: Dict[str, CollaborationRoom] = {}
        self.users: Dict[str, User] = {}
        self.room_locks: Dict[str, asyncio.Lock] = {}
        self.message_handlers: List[Callable[[Dict], None]] = []
    
    async def get_or_create_room(self, incident_id: str) -> CollaborationRoom:
        """Holt oder erstellt einen Kollaborationsraum für einen Incident"""
        if incident_id not in self.rooms:
            self.rooms[incident_id] = CollaborationRoom(incident_id)
            self.room_locks[incident_id] = asyncio.Lock()
        return self.rooms[incident_id]
    
    async def add_user(self, user: User) -> None:
        """Fügt einen Benutzer zum System hinzu"""
        self.users[user.user_id] = user
    
    async def remove_user(self, user_id: str) -> None:
        """Entfernt einen Benutzer aus allen Räumen"""
        if user_id in self.users:
            for room in self.rooms.values():
                await room.remove_participant(user_id)
            del self.users[user_id]
    
    async def join_room(self, user_id: str, incident_id: str) -> bool:
        """Fügt einen Benutzer zu einem Raum hinzu"""
        if user_id not in self.users:
            return False
            
        room = await self.get_or_create_room(incident_id)
        await room.add_participant(user_id)
        
        # Aktualisiere die aktiven Incidents des Benutzers
        self.users[user_id].active_incidents.add(incident_id)
        self.users[user_id].last_seen = datetime.utcnow()
        
        # Sende eine Systemnachricht über den Beitritt
        join_message = ChatMessage(
            incident_id=incident_id,
            user_id="system",
            content=f"{self.users[user_id].username} ist dem Chat beigetreten",
            message_type=MessageType.SYSTEM
        )
        await self.send_message(join_message)
        
        return True
    
    async def leave_room(self, user_id: str, incident_id: str) -> bool:
        """Entfernt einen Benutzer aus einem Raum"""
        if user_id not in self.users or incident_id not in self.rooms:
            return False
            
        room = self.rooms[incident_id]
        await room.remove_participant(user_id)
        
        # Aktualisiere die aktiven Incidents des Benutzers
        self.users[user_id].active_incidents.discard(incident_id)
        self.users[user_id].last_seen = datetime.utcnow()
        
        # Sende eine Systemnachricht über das Verlassen
        leave_message = ChatMessage(
            incident_id=incident_id,
            user_id="system",
            content=f"{self.users[user_id].username} hat den Chat verlassen",
            message_type=MessageType.SYSTEM
        )
        await self.send_message(leave_message)
        
        return True
    
    async def send_message(self, message: ChatMessage) -> bool:
        """Sendet eine Nachricht in einen Raum"""
        if message.incident_id not in self.rooms:
            return False
            
        room = self.rooms[message.incident_id]
        await room.add_message(message)
        
        # Benachrichtige alle registrierten Handler
        message_dict = message.to_dict()
        for handler in self.message_handlers:
            try:
                handler(message_dict)
            except Exception as e:
                print(f"Fehler beim Aufrufen des Nachrichten-Handlers: {e}")
        
        return True
    
    def register_message_handler(self, handler: Callable[[Dict], None]) -> None:
        """Registriert einen Handler für eingehende Nachrichten"""
        self.message_handlers.append(handler)
    
    async def get_incident_participants(self, incident_id: str) -> List[Dict]:
        """Gibt alle Teilnehmer eines Incidents zurück"""
        if incident_id not in self.rooms:
            return []
            
        room = self.rooms[incident_id]
        participant_ids = await room.get_participants()
        
        participants = []
        for user_id in participant_ids:
            if user_id in self.users:
                participants.append(self.users[user_id].to_dict())
        
        return participants
    
    async def get_user_incidents(self, user_id: str) -> List[Dict]:
        """Gibt alle aktiven Incidents eines Benutzers zurück"""
        if user_id not in self.users:
            return []
            
        return [
            {'incident_id': incident_id, 'unread_messages': 0}  # Hier könnte man ungezeigte Nachrichten zählen
            for incident_id in self.users[user_id].active_incidents
        ]

# Globale Instanz für die Verwendung in der Anwendung
collaboration_manager = CollaborationManager()
