# 🛡️ Entwickelt von Cedric Lauterbach
# 🔒 Eigentum: Netzwerk KI Sicherheitsprojekt – 2025

import smtplib
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, List, Optional
import threading
import queue
import time
from config.settings import CONFIG
from utils.logger import log_event

class AlertSystem:
    """Erweiterte Benachrichtigungssystem für Sicherheitsereignisse."""
    
    def __init__(self):
        self.alert_queue = queue.Queue()
        self.alert_worker = None
        self.running = False
        self.alert_history = []
        
    def start(self):
        """Startet das Alert-System."""
        if self.running:
            return
            
        self.running = True
        self.alert_worker = threading.Thread(target=self._process_alerts, daemon=True)
        self.alert_worker.start()
        log_event("[ALERT] Alert-System gestartet")
    
    def stop(self):
        """Stoppt das Alert-System."""
        self.running = False
        if self.alert_worker:
            self.alert_worker.join()
        log_event("[ALERT] Alert-System gestoppt")
    
    def send_alert(self, type: str, title: str, message: str, 
                   severity: str = "MEDIUM", source_ip: str = None, 
                   additional_data: Dict = None):
        """Sendet eine Benachrichtigung.
        
        Args:
            type (str): Typ der Benachrichtigung (z.B. 'ALERT', 'WARNING', 'INFO')
            title (str): Titel der Benachrichtigung
            message (str): Detaillierte Nachricht
            severity (str): Schweregrad (LOW, MEDIUM, HIGH, CRITICAL)
            source_ip (str, optional): Quell-IP, falls verfügbar
            additional_data (Dict, optional): Zusätzliche Daten
        """
        alert = {
            "type": type,
            "title": title,
            "message": message,
            "severity": severity,
            "source_ip": source_ip,
            "timestamp": datetime.now(),
            "additional_data": additional_data or {}
        }
        
        self.alert_queue.put(alert)
    
    def _process_alerts(self):
        """Verarbeitet Benachrichtigungen in der Warteschlange."""
        while self.running:
            try:
                # Warte auf neue Benachrichtigung (mit Timeout)
                alert = self.alert_queue.get(timeout=1)
                
                # Verarbeite die Benachrichtigung
                self._handle_alert(alert)
                
                # Füge zur Historie hinzu
                self.alert_history.append(alert)
                
                # Begrenze Historie-Größe
                if len(self.alert_history) > 1000:
                    self.alert_history = self.alert_history[-500:]
                
                self.alert_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                log_event(f"❌ Fehler bei Alert-Verarbeitung: {e}")
    
    def _handle_alert(self, alert: Dict):
        """Verarbeitet eine einzelne Benachrichtigung."""
        try:
            # Console-Ausgabe
            self._send_console_alert(alert)
            
            # E-Mail-Benachrichtigung
            if CONFIG["email_alerts_enabled"]:
                self._send_email_alert(alert)
            
            # Webhook-Benachrichtigung
            if CONFIG["webhook_alerts_enabled"]:
                self._send_webhook_alert(alert)
                
        except Exception as e:
            log_event(f"❌ Fehler beim Senden der Benachrichtigung: {e}")
    
    def _send_console_alert(self, alert: Dict):
        """Sendet Console-Benachrichtigung."""
        severity_icons = {
            "LOW": "ℹ️",
            "MEDIUM": "⚠️",
            "HIGH": "🚨",
            "CRITICAL": "💥"
        }
        
        icon = severity_icons.get(alert["severity"], "📢")
        timestamp = alert["timestamp"].strftime("%H:%M:%S")
        
        print(f"\n{icon} [{timestamp}] {alert['severity']} - {alert['title']}")
        print(f"   {alert['message']}")
        
        if alert["source_ip"]:
            print(f"   🌐 Quelle: {alert['source_ip']}")
        
        if alert["additional_data"]:
            print(f"   📊 Details: {alert['additional_data']}")
        print("-" * 60)
    
    def test_alert_system(self):
        """Sendet einen Test-Alert, um das Alert-System zu testen."""
        test_alert = {
            "type": "TEST",
            "title": "Test-Alarm",
            "message": "Dies ist ein Test des Alert-Systems.",
            "severity": "INFO",
            "source_ip": "127.0.0.1",
            "additional_data": {"test": True}
        }
        self.alert_queue.put(test_alert)
        log_event("[ALERT] Test-Alarm wurde ausgelöst")
    
    def _send_email_alert(self, alert: Dict):
        """Sendet eine E-Mail-Benachrichtigung."""
        if not CONFIG.get('email_alerts_enabled'):
            return
        
        try:
            # E-Mail-Inhalt erstellen
            subject = f"🛡️ NetzDefender Alert: {alert['title']}"
            body = self._create_email_body(alert)
            
            # E-Mail senden
            msg = MIMEMultipart()
            msg['From'] = CONFIG["email_username"]
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            # SMTP-Verbindung
            with smtplib.SMTP(CONFIG["email_smtp_server"], CONFIG["email_smtp_port"]) as server:
                server.starttls()
                server.login(CONFIG["email_username"], CONFIG["email_password"])
                
                # An alle Empfänger senden
                for recipient in CONFIG["email_recipients"]:
                    msg['To'] = recipient
                    server.send_message(msg)
                    del msg['To']
            
            log_event(f"📧 E-Mail-Alert gesendet: {alert['title']}")
            
        except Exception as e:
            log_event(f"❌ E-Mail-Versand fehlgeschlagen: {e}")
    
    def _create_email_body(self, alert: Dict) -> str:
        """Erstellt HTML-E-Mail-Inhalt."""
        severity_colors = {
            "LOW": "#17a2b8",
            "MEDIUM": "#ffc107", 
            "HIGH": "#fd7e14",
            "CRITICAL": "#dc3545"
        }
        
        color = severity_colors.get(alert["severity"], "#6c757d")
        timestamp = alert["timestamp"].strftime("%d.%m.%Y %H:%M:%S")
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 15px; border-radius: 5px; }}
                .content {{ padding: 20px; border: 1px solid #ddd; border-radius: 5px; margin-top: 10px; }}
                .detail {{ margin: 10px 0; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>🛡️ NetzDefender Sicherheitsalert</h2>
                <p><strong>{alert['title']}</strong></p>
            </div>
            
            <div class="content">
                <div class="detail"><strong>Schweregrad:</strong> {alert['severity']}</div>
                <div class="detail"><strong>Zeitpunkt:</strong> {timestamp}</div>
                <div class="detail"><strong>Typ:</strong> {alert['type']}</div>
                
                {f'<div class="detail"><strong>Quelle:</strong> {alert["source_ip"]}</div>' if alert["source_ip"] else ''}
                
                <div class="detail">
                    <strong>Beschreibung:</strong><br>
                    {alert['message']}
                </div>
                
                {self._format_additional_data(alert.get('additional_data', {}))}
            </div>
            
            <div class="footer">
                <p>Diese Nachricht wurde automatisch von NetzDefender AI generiert.</p>
                <p>© 2025 Cedric Lauterbach - Netzwerk KI Sicherheitsprojekt</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _format_additional_data(self, data: Dict) -> str:
        """Formatiert zusätzliche Daten für E-Mail."""
        if not data:
            return ""
        
        html = "<div class='detail'><strong>Zusätzliche Informationen:</strong><ul>"
        for key, value in data.items():
            html += f"<li><strong>{key}:</strong> {value}</li>"
        html += "</ul></div>"
        
        return html
    
    def _send_webhook_alert(self, alert: Dict):
        """Sendet Webhook-Benachrichtigung."""
        if not CONFIG["webhook_url"]:
            return
        
        try:
            # Webhook-Payload erstellen
            payload = {
                "timestamp": alert["timestamp"].isoformat(),
                "type": alert["type"],
                "title": alert["title"],
                "message": alert["message"],
                "severity": alert["severity"],
                "source_ip": alert["source_ip"],
                "additional_data": alert["additional_data"],
                "system": "NetzDefender AI",
                "version": "2025.1"
            }
            
            # HTTP POST Request
            response = requests.post(
                CONFIG["webhook_url"],
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                log_event(f"🔗 Webhook-Alert gesendet: {alert['title']}")
            else:
                log_event(f"⚠️ Webhook-Fehler {response.status_code}: {alert['title']}")
                
        except Exception as e:
            log_event(f"❌ Webhook-Versand fehlgeschlagen: {e}")
    
    def get_alert_statistics(self) -> Dict:
        """Holt Alert-Statistiken."""
        if not self.alert_history:
            return {"total_alerts": 0}
        
        # Zähle Alerts nach Schweregrad
        severity_counts = {}
        type_counts = {}
        
        for alert in self.alert_history:
            severity = alert["severity"]
            alert_type = alert["type"]
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
        
        return {
            "total_alerts": len(self.alert_history),
            "severity_breakdown": severity_counts,
            "type_breakdown": type_counts,
            "last_alert": self.alert_history[-1]["timestamp"].isoformat() if self.alert_history else None
        }
    
    def get_recent_alerts(self, limit: int = 50) -> List[Dict]:
        """Holt die neuesten Alerts."""
        recent = self.alert_history[-limit:] if len(self.alert_history) > limit else self.alert_history
        
        # Konvertiere datetime zu string für JSON-Serialisierung
        for alert in recent:
            alert["timestamp"] = alert["timestamp"].isoformat()
        
        return recent
    
    def test_alert_system(self):
        """Testet das Alert-System."""
        test_alerts = [
            {
                "type": "TEST",
                "title": "System-Test",
                "message": "Dies ist ein Test des Alert-Systems.",
                "severity": "LOW"
            },
            {
                "type": "TEST_ATTACK",
                "title": "Simulierter Angriff",
                "message": "Simulierter Angriff für System-Test erkannt.",
                "severity": "HIGH",
                "source_ip": "192.0.2.1",
                "additional_data": {"test_mode": True, "connections": 75}
            }
        ]
        
        for alert in test_alerts:
            self.send_alert(**alert)
            time.sleep(1)
        
        log_event("[TEST] Alert-System Test durchgeführt")

# Globale Alert-System-Instanz
alert_system = AlertSystem()
