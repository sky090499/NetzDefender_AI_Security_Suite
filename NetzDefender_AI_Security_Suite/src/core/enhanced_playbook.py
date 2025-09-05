"""
Erweiterte Playbook-Funktionalität für die Incident Response
"""
from enum import Enum
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
import uuid

class PlaybookActionType(Enum):
    MITIGATION = "mitigation"
    CONTAINMENT = "containment"
    ERADICATION = "eradication"
    RECOVERY = "recovery"
    NOTIFICATION = "notification"
    CUSTOM = "custom"

@dataclass
class PlaybookAction:
    """Einzelne Aktion innerhalb eines Playbooks"""
    name: str
    description: str
    action_type: PlaybookActionType
    parameters: Dict[str, Any]
    action_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    timeout: int = 300  # in Sekunden
    required_approval: bool = False
    
    def to_dict(self) -> Dict:
        return {
            'action_id': self.action_id,
            'name': self.name,
            'description': self.description,
            'action_type': self.action_type.value,
            'parameters': self.parameters,
            'conditions': self.conditions,
            'timeout': self.timeout,
            'required_approval': self.required_approval
        }

@dataclass
class Playbook:
    """Erweitertes Playbook mit KI-Funktionen"""
    name: str
    description: str
    playbook_id: str = field(default_factory=lambda: f"pb_{uuid.uuid4().hex[:8]}")
    version: str = "1.0"
    severity_threshold: str = "medium"  # low, medium, high, critical
    mitre_techniques: List[str] = field(default_factory=list)
    actions: List[PlaybookAction] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    enabled: bool = True
    
    def add_action(self, action: PlaybookAction) -> None:
        """Fügt eine Aktion zum Playbook hinzu"""
        self.actions.append(action)
        self.updated_at = datetime.utcnow()
    
    def validate(self) -> bool:
        """Validiert das Playbook auf Konsistenz"""
        if not self.name or not self.actions:
            return False
        return all(action.name and action.action_type for action in self.actions)
    
    def to_dict(self) -> Dict:
        """Konvertiert das Playbook in ein Dictionary"""
        return {
            'playbook_id': self.playbook_id,
            'name': self.name,
            'description': self.description,
            'version': self.version,
            'severity_threshold': self.severity_threshold,
            'mitre_techniques': self.mitre_techniques,
            'actions': [action.to_dict() for action in self.actions],
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'enabled': self.enabled
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Playbook':
        """Erstellt ein Playbook aus einem Dictionary"""
        playbook = cls(
            playbook_id=data.get('playbook_id', f"pb_{uuid.uuid4().hex[:8]}"),
            name=data['name'],
            description=data.get('description', ''),
            version=data.get('version', '1.0'),
            severity_threshold=data.get('severity_threshold', 'medium'),
            mitre_techniques=data.get('mitre_techniques', []),
            tags=data.get('tags', []),
            enabled=data.get('enabled', True)
        )
        
        for action_data in data.get('actions', []):
            action = PlaybookAction(
                action_id=action_data.get('action_id', str(uuid.uuid4())),
                name=action_data['name'],
                description=action_data.get('description', ''),
                action_type=PlaybookActionType(action_data['action_type']),
                parameters=action_data.get('parameters', {}),
                conditions=action_data.get('conditions', []),
                timeout=action_data.get('timeout', 300),
                required_approval=action_data.get('required_approval', False)
            )
            playbook.add_action(action)
            
        return playbook

class PlaybookManager:
    """Verwaltet die Ausführung und Speicherung von Playbooks"""
    
    def __init__(self, storage_path: str = "playbooks"):
        self.storage_path = storage_path
        self.playbooks: Dict[str, Playbook] = {}
        self._load_playbooks()
    
    def _load_playbooks(self) -> None:
        """Lädt gespeicherte Playbooks aus dem Dateisystem"""
        # In einer echten Implementierung würden hier Playbooks aus einer Datenbank oder Dateien geladen
        pass
    
    def save_playbook(self, playbook: Playbook) -> bool:
        """Speichert ein Playbook"""
        if not playbook.validate():
            return False
            
        self.playbooks[playbook.playbook_id] = playbook
        # In einer echten Implementierung würde hier das Playbook gespeichert werden
        return True
    
    def get_playbook(self, playbook_id: str) -> Optional[Playbook]:
        """Holt ein Playbook anhand seiner ID"""
        return self.playbooks.get(playbook_id)
    
    def find_playbooks(self, **filters) -> List[Playbook]:
        """Findet Playbooks basierend auf Filtern"""
        results = list(self.playbooks.values())
        
        for key, value in filters.items():
            if key == 'tag':
                results = [p for p in results if value in p.tags]
            elif key == 'mitre_technique':
                results = [p for p in results if value in p.mitre_techniques]
            elif key == 'severity':
                # Logik zur Filterung nach Schweregrad
                results = [p for p in results if p.severity_threshold == value]
                
        return results
    
    def execute_playbook(self, playbook_id: str, context: Dict) -> Dict:
        """Führt ein Playbook aus"""
        playbook = self.get_playbook(playbook_id)
        if not playbook or not playbook.enabled:
            return {'success': False, 'error': 'Playbook nicht gefunden oder deaktiviert'}
        
        results = []
        
        for action in playbook.actions:
            try:
                # Hier würde die eigentliche Ausführungslogik stehen
                result = self._execute_action(action, context)
                results.append({
                    'action_id': action.action_id,
                    'success': result['success'],
                    'output': result.get('output'),
                    'error': result.get('error')
                })
                
                if not result['success'] and action.required_approval:
                    break
                    
            except Exception as e:
                results.append({
                    'action_id': action.action_id,
                    'success': False,
                    'error': str(e)
                })
                break
                
        return {
            'playbook_id': playbook_id,
            'execution_id': str(uuid.uuid4()),
            'timestamp': datetime.utcnow().isoformat(),
            'results': results,
            'success': all(r['success'] for r in results)
        }
    
    def _execute_action(self, action: PlaybookAction, context: Dict) -> Dict:
        """Führt eine einzelne Aktion aus"""
        # Hier würde die eigentliche Ausführungslogik für jede Aktion stehen
        # Dies ist nur ein Platzhalter
        return {
            'success': True,
            'output': f"Aktion {action.name} erfolgreich ausgeführt"
        }
