from flask import Flask, render_template_string

app = Flask(__name__)

@app.route('/')
def test_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>NetzDefender AI - Test Dashboard</title>
        <style>
            body { 
                font-family: Arial, sans-serif; 
                background: #f0f2f5;
                margin: 0;
                padding: 20px;
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 {
                color: #1976d2;
                text-align: center;
            }
            .status {
                padding: 20px;
                background: #e8f5e9;
                border-left: 5px solid #4caf50;
                margin: 20px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 NetzDefender AI - Test Dashboard</h1>
            <div class="status">
                <h2>✅ System erfolgreich gestartet!</h2>
                <p>Das Dashboard wurde erfolgreich geladen. Das bedeutet, dass der Flask-Server korrekt läuft.</p>
                <p>Nächste Schritte:</p>
                <ol>
                    <li>Überprüfen Sie die Server-Logs für weitere Informationen</li>
                    <li>Stellen Sie sicher, dass alle Abhängigkeiten installiert sind</li>
                    <li>Konsultieren Sie die Dokumentation für die Konfiguration</li>
                </ol>
            </div>
            <div>
                <h3>System-Informationen:</h3>
                <ul>
                    <li>Server: Läuft auf Port 8080</li>
                    <li>Status: Aktiv</li>
                    <li>Version: 1.0.0</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    print("[TEST] Starte Test-Dashboard auf http://127.0.0.1:8080")
    app.run(host='127.0.0.1', port=8080, debug=True)
