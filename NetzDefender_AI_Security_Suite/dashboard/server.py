import http.server
import socketserver
import webbrowser
import os
from urllib.parse import urlparse, parse_qs
import json
from datetime import datetime, timedelta
import random

PORT = 8000
HOST = 'localhost'

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(os.path.abspath(__file__)), **kwargs)
    
    def do_GET(self):
        # Handle API endpoints
        if self.path.startswith('/api/'):
            self.handle_api()
            return
            
        # Serve static files
        return super().do_GET()
    
    def handle_api(self):
        if self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Generate some sample data
            now = datetime.utcnow()
            logs = [
                f"[{now.strftime('%H:%M:%S')}] System started",
                f"[{now.strftime('%H:%M:%S')}] Monitoring active"
            ]
            
            # Add some random logs
            for i in range(10):
                log_time = (now - timedelta(minutes=random.randint(1, 60))).strftime('%H:%M:%S')
                logs.append(f"[{log_time}] Security check completed")
            
            # Generate alerts
            alerts = [
                {"id": 1, "severity": "warning", "msg": "Ungewöhnliche Login-Versuche"},
                {"id": 2, "severity": "critical", "msg": "Verdacht auf Datenabfluss"}
            ]
            
            # Generate attack data
            attack_series = []
            for i in range(12):
                attack_series.append({
                    "t": f"{i+1}h",
                    "attacks": max(0, round(4 + (i % 3) + random.random() * 2))
                })
            
            response = {
                "status": "operational",
                "logs": logs,
                "alerts": alerts,
                "attack_series": attack_series,
                "blacklist": ["203.0.113.24", "198.51.100.77"],
                "timestamp": now.isoformat()
            }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    handler = DashboardHandler
    
    with socketserver.TCPServer((HOST, PORT), handler) as httpd:
        print(f"Server started at http://{HOST}:{PORT}")
        webbrowser.open(f'http://{HOST}:{PORT}')
        httpd.serve_forever()

if __name__ == '__main__':
    run_server()
