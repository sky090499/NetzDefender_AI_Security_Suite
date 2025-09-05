import os
from flask import Flask, send_from_directory

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')

@app.route('/')
def serve_dashboard():
    return send_from_directory('templates', 'admin_dashboard.html')

@app.route('/<path:path>')
def serve_static(path):
    # Versuche, die Datei aus dem static-Ordner zu servieren
    return send_from_directory('static', path)

if __name__ == '__main__':
    print("Starte einfachen Server...")
    print(f"Aktuelles Verzeichnis: {os.getcwd()}")
    print(f"Template-Pfad: {os.path.abspath('templates')}")
    print(f"Existiert templates/admin_dashboard.html? {os.path.exists('templates/admin_dashboard.html')}")
    
    app.run(host='0.0.0.0', port=8080, debug=True)
