from flask import Flask, render_template
import os

app = Flask(__name__)

@app.route('/')
def test():
    # Aktuelles Arbeitsverzeichnis ausgeben
    print("Aktuelles Arbeitsverzeichnis:", os.getcwd())
    
    # Template-Verzeichnis überprüfen
    template_path = os.path.join(os.path.dirname(__file__), 'templates', 'admin_dashboard.html')
    print("Vollständiger Pfad zur Template-Datei:", template_path)
    print("Existiert die Datei?", os.path.exists(template_path))
    
    try:
        return render_template('admin_dashboard.html')
    except Exception as e:
        return f"Fehler: {str(e)}"

if __name__ == '__main__':
    print("Starte Testserver...")
    app.run(host='0.0.0.0', port=8080, debug=True)
