"""
Echtzeit-Zusammenarbeit für Incident Response Teams
"""
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Callable, Any
import asyncio
import json
import uuid
from datetime import datetime

class UserRole(Enum):
    """Rollen für Benutzer in der Zusammenarbeit"""
    ADMIN = "admin"
    ANALYST = "analyst"
    RESPONDER = "responder"
    OBSERVER = "observer"

class MessageType(Enum):
    """Arten von Nachrichten im Chat"""
    TEXT = "text"
    SYSTEM = "system"
    COMMAND = "command"
    FILE = "file"
    STATUS_UPDATE = "status_update"

@dataclass
class User:
    """Benutzer im Kollaborationssystem"""
    user_id: str
    name: str
    email: str
    role: UserRole = UserRole.OBSERVER
    online: bool = False
    last_seen: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        """Konvertiert den Benutzer in ein Dictionary"""
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'role': self.role.value,
            'online': self.online,
            'last_seen': self.last_seen.isoformat()
        }

@dataclass
class ChatMessage:
    """Einzelne Chat-Nachricht"""
    room_id: str
    user_id: str
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_type: MessageType = MessageType.TEXT
    content: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Konvertiert die Nachricht in ein Dictionary"""
        return {
            'message_id': self.message_id,
            'room_id': self.room_id,
            'user_id': self.user_id,
            'message_type': self.message_type.value,
            'content': self.content,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }

class CollaborationRoom:
    """Ein Raum für die Zusammenarbeit an einem Incident"""
    
    def __init__(self, room_id: str, name: str, created_by: str):
        self.room_id = room_id
        self.name = name
        self.created_by = created_by
        self.created_at = datetime.utcnow()
        self.updated_at = self.created_at
        self.members: Dict[str, User] = {}
        self.messages: List[ChatMessage] = []
        self.handlers: List[Callable] = []
    
    async def add_message(self, message: ChatMessage) -> None:
        """Fügt eine Nachricht zum Raum hinzu und benachrichtigt alle Handler"""
        self.messages.append(message)
        self.updated_at = datetime.utcnow()
        
        # Benachrichtige alle registrierten Handler
        for handler in self.handlers:
            try:
                await handler(message)
            except Exception as e:
                print(f"Fehler beim Benachrichtigen eines Handlers: {e}")
    
    async def add_member(self, user: User) -> None:
        """Fügt einen Benutzer zum Raum hinzu"""
        self.members[user.user_id] = user
        self.updated_at = datetime.utcnow()
    
    async def remove_member(self, user_id: str) -> bool:
        """Entfernt einen Benutzer aus dem Raum"""
        if user_id in self.members:
            del self.members[user_id]
            self.updated_at = datetime.utcnow()
            return True
        return False
    
    def register_handler(self, handler: Callable) -> None:
        """Registriert einen Handler für neue Nachrichten"""
        self.handlers.append(handler)
    
    def unregister_handler(self, handler: Callable) -> None:
        """Entfernt einen Handler"""
        if handler in self.handlers:
            self.handlers.remove(handler)
    
    async def get_recent_messages(self, limit: int = 50) -> List[Dict]:
        """Holt die neuesten Nachrichten aus dem Raum"""
        return [msg.to_dict() for msg in self.messages[-limit:]]
    
    def to_dict(self) -> Dict:
        """Konvertiert den Raum in ein Dictionary"""
        return {
            'room_id': self.room_id,
            'name': self.name,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'member_count': len(self.members),
            'message_count': len(self.messages)
        }

class CollaborationManager:
    """Zentrale Verwaltung für Kollaborationsräume"""
    
    def __init__(self):
        self.rooms: Dict[str, CollaborationRoom] = {}
        self.users: Dict[str, User] = {}
    
    async def create_room(self, name: str, created_by: str) -> CollaborationRoom:
        """Erstellt einen neuen Kollaborationsraum"""
        room_id = f"room_{uuid.uuid4().hex[:8]}"
        room = CollaborationRoom(room_id, name, created_by)
        self.rooms[room_id] = room
        
        # Ersteller dem Raum hinzufügen
        if created_by in self.users:
            await room.add_member(self.users[created_by])
            
        return room
    
    def get_room(self, room_id: str) -> Optional[CollaborationRoom]:
        """Holt einen Kollaborationsraum anhand seiner ID"""
        return self.rooms.get(room_id)
    
    def delete_room(self, room_id: str) -> bool:
        """Löscht einen Kollaborationsraum"""
        if room_id in self.rooms:
            del self.rooms[room_id]
            return True
        return False
    
    async def register_user(self, user: User) -> None:
        """Registriert einen neuen Benutzer"""
        self.users[user.user_id] = user
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Holt einen Benutzer anhand seiner ID"""
        return self.users.get(user_id)
    
    async def send_message(
        self, 
        room_id: str, 
        user_id: str, 
        content: str, 
        message_type: MessageType = MessageType.TEXT,
        metadata: Optional[Dict] = None
    ) -> Optional[ChatMessage]:
        """Sendet eine Nachricht in einen Raum"""
        if room_id not in self.rooms or user_id not in self.users:
            return None
            
        message = ChatMessage(
            room_id=room_id,
            user_id=user_id,
            message_type=message_type,
            content=content,
            metadata=metadata or {}
        )
        
        room = self.rooms[room_id]
        await room.add_message(message)
        return message
    
    def list_rooms(self) -> List[Dict]:
        """Listet alle verfügbaren Räume auf"""
        return [room.to_dict() for room in self.rooms.values()]
    
    def get_room_members(self, room_id: str) -> List[Dict]:
        """Listet alle Mitglieder eines Raums auf"""
        if room_id not in self.rooms:
            return []
        return [user.to_dict() for user in self.rooms[room_id].members.values()]
    
    async def join_room(self, room_id: str, user_id: str) -> bool:
        """Fügt einen Benutzer einem Raum hinzu"""
        if room_id not in self.rooms or user_id not in self.users:
            return False
        
        room = self.rooms[room_id]
        user = self.users[user_id]
        await room.add_member(user)
        return True
    
    async def leave_room(self, room_id: str, user_id: str) -> bool:
        """Entfernt einen Benutzer aus einem Raum"""
        if room_id not in self.rooms or user_id not in self.users:
            return False
            
        room = self.rooms[room_id]
        return await room.remove_member(user_id)

# Globale Instanz des CollaborationManagers
collaboration_manager = CollaborationManager()
