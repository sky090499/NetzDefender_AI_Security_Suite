"""
NetzDefender AI Security Suite - Core Module
"""

# Importiere wichtige Komponenten für einfacheren Zugriff
from .enhanced_playbook import Playbook, PlaybookAction, PlaybookActionType, PlaybookManager
from .ai_forensics import AIForensicAnalyzer, ForensicArtifact, EvidenceType, ThreatLevel, ForensicAnalysisResult
from .collaboration import collaboration_manager, MessageType, User, UserRole, CollaborationRoom, ChatMessage

__all__ = [
    'Playbook', 'PlaybookAction', 'PlaybookActionType', 'PlaybookManager',
    'AIForensicAnalyzer', 'ForensicArtifact', 'EvidenceType', 'ThreatLevel', 'ForensicAnalysisResult',
    'collaboration_manager', 'MessageType', 'User', 'UserRole', 'CollaborationRoom', 'ChatMessage'
]
