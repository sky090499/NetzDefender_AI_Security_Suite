# 🛡️ NetzDefender AI - Intelligenter Assistent
# 🔒 Entwickelt von Cedric Lauterbach - 2025

import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from core.database import db
from core.network_monitor import network_monitor
from core.alert_system import alert_system

class NetzDefenderAI_Assistant:
    """Intelligenter KI-Assistent für Sicherheitsabfragen."""
    
    def __init__(self):
        self.conversation_history = []
        self.context_memory = {}
        
        # Vordefinierte Antwortmuster
        self.response_patterns = {
            'greeting': [
                'hallo', 'hi', 'guten tag', 'servus', 'moin', 'hey'
            ],
            'attack_query': [
                'angriff', 'attack', 'bedrohung', 'gefahr', 'verdächtig', 'hack'
            ],
            'status_query': [
                'status', 'zustand', 'system', 'läuft', 'funktioniert'
            ],
            'statistics': [
                'statistik', 'zahlen', 'daten', 'übersicht', 'zusammenfassung'
            ],
            'help': [
                'hilfe', 'help', 'was kannst du', 'befehle', 'funktionen'
            ]
        }
    
    def process_query(self, user_input: str, user_id: str = "default") -> Dict:
        """Verarbeitet eine Benutzeranfrage und gibt eine intelligente Antwort."""
        
        # Normalisiere Input
        query = user_input.lower().strip()
        
        # Speichere in Conversation History
        self.conversation_history.append({
            'timestamp': datetime.now(),
            'user_id': user_id,
            'query': user_input,
            'processed_query': query
        })
        
        # Analysiere Intent
        intent = self._analyze_intent(query)
        
        # Generiere Antwort basierend auf Intent
        response = self._generate_response(intent, query, user_id)
        
        # Speichere Antwort
        self.conversation_history[-1]['response'] = response
        
        return {
            'intent': intent,
            'response': response['message'],
            'data': response.get('data'),
            'suggestions': response.get('suggestions', []),
            'timestamp': datetime.now().isoformat()
        }
    
    def _analyze_intent(self, query: str) -> str:
        """Analysiert die Absicht der Benutzeranfrage."""
        
        # Begrüßung
        if any(word in query for word in self.response_patterns['greeting']):
            return 'greeting'
        
        # Angriffs-Abfragen
        if any(word in query for word in self.response_patterns['attack_query']):
            if 'heute' in query or 'heute' in query:
                return 'attacks_today'
            elif 'letzte' in query or 'recent' in query:
                return 'recent_attacks'
            elif 'alle' in query or 'list' in query:
                return 'all_attacks'
            else:
                return 'general_attacks'
        
        # Status-Abfragen
        if any(word in query for word in self.response_patterns['status_query']):
            return 'system_status'
        
        # Statistiken
        if any(word in query for word in self.response_patterns['statistics']):
            return 'statistics'
        
        # Hilfe
        if any(word in query for word in self.response_patterns['help']):
            return 'help'
        
        # Spezifische IP-Abfragen
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        if re.search(ip_pattern, query):
            return 'ip_query'
        
        # Zeitbasierte Abfragen
        if any(word in query for word in ['stunde', 'tag', 'woche', 'monat']):
            return 'time_based_query'
        
        return 'general'
    
    def _generate_response(self, intent: str, query: str, user_id: str) -> Dict:
        """Generiert eine intelligente Antwort basierend auf dem Intent."""
        
        try:
            if intent == 'greeting':
                return {
                    'message': "🛡️ Hallo! Ich bin dein NetzDefender AI Assistent. Ich kann dir bei Sicherheitsfragen helfen. Was möchtest du wissen?",
                    'suggestions': [
                        "Gab es heute Angriffe?",
                        "Zeige mir den Systemstatus",
                        "Welche IPs sind verdächtig?",
                        "Statistiken der letzten Woche"
                    ]
                }
            
            elif intent == 'attacks_today':
                stats = db.get_attack_statistics(24)
                return {
                    'message': f"📊 Heute gab es {stats['total_attacks']} Angriffe. " + 
                              (f"Die aktivste Angreifer-IP war {stats['top_attackers'][0][0]} mit {stats['top_attackers'][0][1]} Angriffen." 
                               if stats['top_attackers'] else "Keine spezifischen Angreifer identifiziert."),
                    'data': stats,
                    'suggestions': ["Zeige Details zu den Angriffen", "Welche Angriffstypen?", "Systemstatus prüfen"]
                }
            
            elif intent == 'recent_attacks':
                events = db.get_recent_events(10)
                if events:
                    latest = events[0]
                    return {
                        'message': f"🚨 Der letzte Angriff war um {latest['timestamp']} von IP {latest['source_ip']}. " +
                                  f"Typ: {latest['event_type']}. Insgesamt {len(events)} Ereignisse in der letzten Zeit.",
                        'data': events,
                        'suggestions': ["Details zum letzten Angriff", "Alle Angriffe heute", "IP-Details anzeigen"]
                    }
                else:
                    return {
                        'message': "✅ Großartig! Keine aktuellen Angriffe erkannt. Das System läuft sicher.",
                        'suggestions': ["Systemstatus prüfen", "Statistiken anzeigen", "Präventive Maßnahmen"]
                    }
            
            elif intent == 'system_status':
                stats = network_monitor.get_network_statistics()
                alert_stats = alert_system.get_alert_statistics()
                
                status_msg = f"🟢 System läuft normal. " + \
                           f"Überwachung: {'Aktiv' if stats.get('monitoring_active') else 'Inaktiv'}, " + \
                           f"{stats.get('total_connections', 0)} aktive Verbindungen, " + \
                           f"{stats.get('suspicious_ips_count', 0)} verdächtige IPs, " + \
                           f"{alert_stats.get('total_alerts', 0)} Alerts heute."
                
                return {
                    'message': status_msg,
                    'data': {'network': stats, 'alerts': alert_stats},
                    'suggestions': ["Verdächtige IPs anzeigen", "Alert-Details", "Performance-Metriken"]
                }
            
            elif intent == 'statistics':
                stats_24h = db.get_attack_statistics(24)
                stats_7d = db.get_attack_statistics(168)  # 7 Tage
                
                return {
                    'message': f"📈 Sicherheitsstatistiken:\n" + \
                              f"• Letzte 24h: {stats_24h['total_attacks']} Angriffe\n" + \
                              f"• Letzte 7 Tage: {stats_7d['total_attacks']} Angriffe\n" + \
                              f"• Trend: {'Steigend' if stats_24h['total_attacks'] > stats_7d['total_attacks']/7 else 'Fallend'}",
                    'data': {'24h': stats_24h, '7d': stats_7d},
                    'suggestions': ["Top Angreifer", "Angriffstypen", "Zeitliche Verteilung"]
                }
            
            elif intent == 'ip_query':
                # Extrahiere IP aus Query
                ip_match = re.search(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', query)
                if ip_match:
                    ip = ip_match.group()
                    
                    # Prüfe IP-Status
                    is_blacklisted = db.is_blacklisted(ip)
                    is_whitelisted = db.is_whitelisted(ip)
                    
                    # Suche Events für diese IP
                    # Vereinfachte Implementierung - in echter App würde man DB abfragen
                    
                    status = "🔴 Blacklisted" if is_blacklisted else "🟢 Clean"
                    if is_whitelisted:
                        status = "⚪ Whitelisted"
                    
                    return {
                        'message': f"🔍 IP-Analyse für {ip}:\nStatus: {status}\n" + \
                                  ("Diese IP ist als vertrauenswürdig eingestuft." if is_whitelisted else
                                   "Diese IP ist gesperrt wegen verdächtiger Aktivitäten." if is_blacklisted else
                                   "Diese IP ist aktuell nicht auffällig."),
                        'data': {'ip': ip, 'blacklisted': is_blacklisted, 'whitelisted': is_whitelisted},
                        'suggestions': ["IP-Details", "Ähnliche IPs", "Blacklist-Grund"]
                    }
            
            elif intent == 'help':
                return {
                    'message': "🤖 Ich kann dir bei folgenden Fragen helfen:\n\n" + \
                              "📊 **Angriffe & Sicherheit:**\n" + \
                              "• 'Gab es heute Angriffe?'\n" + \
                              "• 'Zeige mir die letzten Angriffe'\n" + \
                              "• 'Welche IPs sind verdächtig?'\n\n" + \
                              "⚙️ **System & Status:**\n" + \
                              "• 'Wie ist der Systemstatus?'\n" + \
                              "• 'Läuft das Monitoring?'\n\n" + \
                              "📈 **Statistiken & Analysen:**\n" + \
                              "• 'Zeige mir Statistiken'\n" + \
                              "• 'Trends der letzten Woche'\n\n" + \
                              "🔍 **Spezifische Abfragen:**\n" + \
                              "• 'Prüfe IP 192.168.1.100'\n" + \
                              "• 'Angriffe der letzten Stunde'",
                    'suggestions': ["Systemstatus", "Heutige Angriffe", "Statistiken", "IP prüfen"]
                }
            
            else:  # general
                return {
                    'message': "🤔 Entschuldigung, ich habe deine Frage nicht ganz verstanden. " + \
                              "Kannst du spezifischer fragen? Zum Beispiel nach Angriffen, Systemstatus oder Statistiken?",
                    'suggestions': ["Hilfe anzeigen", "Systemstatus", "Letzte Angriffe", "Statistiken"]
                }
        
        except Exception as e:
            return {
                'message': f"❌ Es gab einen Fehler bei der Verarbeitung deiner Anfrage: {str(e)}",
                'suggestions': ["Erneut versuchen", "Hilfe anzeigen", "Systemstatus"]
            }
    
    def get_attack_summary(self, hours: int = 24) -> Dict:
        """Erstellt eine Zusammenfassung der Angriffe für die App."""
        stats = db.get_attack_statistics(hours)
        events = db.get_recent_events(20)
        
        return {
            'period': f"Letzte {hours} Stunden",
            'total_attacks': stats['total_attacks'],
            'top_attackers': stats['top_attackers'][:5],
            'attack_types': stats['attack_types'],
            'recent_events': events[:10],
            'severity_breakdown': self._analyze_severity(events),
            'recommendations': self._generate_recommendations(stats)
        }
    
    def _analyze_severity(self, events: List[Dict]) -> Dict:
        """Analysiert die Schweregrade der Ereignisse."""
        severity_count = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
        
        for event in events:
            severity = event.get('severity', 'MEDIUM')
            severity_count[severity] = severity_count.get(severity, 0) + 1
        
        return severity_count
    
    def _generate_recommendations(self, stats: Dict) -> List[str]:
        """Generiert Sicherheitsempfehlungen basierend auf Statistiken."""
        recommendations = []
        
        if stats['total_attacks'] > 50:
            recommendations.append("🚨 Hohe Angriffsaktivität erkannt - Sicherheitsmaßnahmen verstärken")
        
        if len(stats['top_attackers']) > 10:
            recommendations.append("🔒 Viele verschiedene Angreifer - Firewall-Regeln überprüfen")
        
        if not recommendations:
            recommendations.append("✅ Sicherheitslage ist stabil - Weiter überwachen")
        
        return recommendations

# Globale Assistent-Instanz
ai_assistant = NetzDefenderAI_Assistant()
