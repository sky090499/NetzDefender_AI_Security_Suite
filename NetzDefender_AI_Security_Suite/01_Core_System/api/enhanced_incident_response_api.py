"""
🛡️ Erweiterte Incident Response API
Erweitert die bestehende API um KI-gestützte Funktionen und Echtzeit-Zusammenarbeit
"""

from flask import Blueprint, request, jsonify, abort
from datetime import datetime
import json
import uuid
from typing import Dict, List, Any, Optional
import asyncio

# Importiere die zuvor erstellten Module
from core.enhanced_playbook import Playbook, PlaybookAction, PlaybookManager, PlaybookActionType
from core.ai_forensics import AIForensicAnalyzer, ForensicArtifact, EvidenceType, ThreatLevel
from core.collaboration import collaboration_manager, MessageType, User, UserRole

# Erstelle einen Blueprint für die erweiterte API
bp = Blueprint('enhanced_incident_response', __name__, url_prefix='/api/v2')

# Initialisiere die Komponenten
playbook_manager = PlaybookManager()
forensic_analyzer = AIForensicAnalyzer()

# Hilfsfunktionen
def get_current_user() -> User:
    """Holt den aktuellen Benutzer (in einer echten Anwendung aus dem Auth-System)"""
    # Dies ist ein Platzhalter - in einer echten Anwendung würde dies aus der Session kommen
    return User(
        user_id="current_user",
        username="admin",
        email="admin@example.com",
        role=UserRole.ADMIN
    )

# API-Routen
@bp.route('/playbooks', methods=['GET'])
def list_playbooks():
    """Listet alle verfügbaren Playbooks auf"""
    try:
        playbooks = playbook_manager.playbooks.values()
        return jsonify({
            'playbooks': [p.to_dict() for p in playbooks],
            'count': len(playbook_manager.playbooks)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/playbooks', methods=['POST'])
def create_playbook():
    """Erstellt ein neues Playbook"""
    try:
        data = request.get_json()
        playbook = Playbook.from_dict(data)
        
        if not playbook.validate():
            return jsonify({'error': 'Ungültige Playbook-Daten'}), 400
            
        if playbook_manager.save_playbook(playbook):
            return jsonify({
                'message': 'Playbook erfolgreich erstellt',
                'playbook_id': playbook.playbook_id,
                'playbook': playbook.to_dict()
            }), 201
        else:
            return jsonify({'error': 'Fehler beim Speichern des Playbooks'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/playbooks/<playbook_id>/execute', methods=['POST'])
def execute_playbook(playbook_id: str):
    """Führt ein Playbook aus"""
    try:
        context = request.get_json() or {}
        result = playbook_manager.execute_playbook(playbook_id, context)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/forensics/analyze', methods=['POST'])
def analyze_evidence():
    """Analysiert ein forensisches Beweisstück"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Keine Datei hochgeladen'}), 400
            
        file = request.files['file']
        evidence_type = request.form.get('evidence_type', 'other')
        
        # Erstelle ein Forensik-Artefakt
        artifact = ForensicArtifact(
            name=file.filename,
            evidence_type=EvidenceType(evidence_type),
            source=request.remote_addr,
            content=file.read(),
            content_type=file.content_type
        )
        
        # Führe die Analyse durch
        result = forensic_analyzer.analyze_artifact(artifact)
        
        return jsonify({
            'analysis': result.to_dict(),
            'artifact': artifact.to_dict()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/collaboration/incidents/<incident_id>/messages', methods=['GET'])
async def get_chat_messages(incident_id: str):
    """Holt die Chat-Nachrichten für einen Incident"""
    try:
        limit = request.args.get('limit', 100, type=int)
        room = await collaboration_manager.get_or_create_room(incident_id)
        messages = await room.get_recent_messages(limit)
        return jsonify({'messages': messages})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/collaboration/incidents/<incident_id>/messages', methods=['POST'])
async def send_chat_message(incident_id: str):
    """Sendet eine Chat-Nachricht"""
    try:
        data = request.get_json()
        user = get_current_user()
        
        message = {
            'incident_id': incident_id,
            'user_id': user.user_id,
            'username': user.username,
            'content': data.get('content', ''),
            'message_type': data.get('message_type', 'chat')
        }
        
        # In einer echten Anwendung würde dies über WebSockets geschehen
        await collaboration_manager.send_message(message)
        
        return jsonify({'status': 'Nachricht gesendet'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/collaboration/incidents/<incident_id>/participants', methods=['GET'])
async def get_participants(incident_id: str):
    """Holt die Teilnehmer eines Incidents"""
    try:
        participants = await collaboration_manager.get_incident_participants(incident_id)
        return jsonify({'participants': participants})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/collaboration/incidents/<incident_id>/join', methods=['POST'])
async def join_incident(incident_id: str):
    """Tritt einem Incident als Teilnehmer bei"""
    try:
        user = get_current_user()
        success = await collaboration_manager.join_room(user.user_id, incident_id)
        
        if success:
            return jsonify({'status': 'Beigetreten'})
        else:
            return jsonify({'error': 'Konnte nicht beitreten'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/collaboration/incidents/<incident_id>/leave', methods=['POST'])
async def leave_incident(incident_id: str):
    """Verlässt einen Incident"""
    try:
        user = get_current_user()
        success = await collaboration_manager.leave_room(user.user_id, incident_id)
        
        if success:
            return jsonify({'status': 'Verlassen'})
        else:
            return jsonify({'error': 'Konnte nicht verlassen'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# WebSocket-Endpunkte (Beispiel - würde in einer echten Anwendung implementiert werden)
@bp.route('/ws/incidents/<incident_id>')
async def incident_websocket(incident_id: str):
    """WebSocket-Endpunkt für Echtzeit-Updates"""
    # In einer echten Implementierung würden hier WebSockets verwendet werden
    return jsonify({'error': 'WebSockets werden in dieser Demo nicht unterstützt'}), 501

def init_app(app):
    """Initialisiert die API mit der Flask-App"""
    app.register_blueprint(bp)
