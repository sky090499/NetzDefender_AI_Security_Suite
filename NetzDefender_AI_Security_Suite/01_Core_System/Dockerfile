# 🛡️ NetzDefender AI - Docker Container
# 🔒 Entwickelt von Cedric Lauterbach - 2025

FROM python:3.11-slim

# Metadaten
LABEL maintainer="Cedric Lauterbach"
LABEL description="NetzDefender AI - Intelligentes Netzwerk-Sicherheitssystem"
LABEL version="2025.1.0"

# Arbeitsverzeichnis
WORKDIR /app

# Systemabhängigkeiten installieren
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    libpcap-dev \
    net-tools \
    procps \
    && rm -rf /var/lib/apt/lists/*

# Python-Abhängigkeiten kopieren und installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Anwendungscode kopieren
COPY . .

# Verzeichnisse für Daten erstellen
RUN mkdir -p /app/data /app/logs /app/models

# Berechtigungen setzen
RUN chmod +x main.py

# Ports freigeben
EXPOSE 5000

# Umgebungsvariablen
ENV PYTHONPATH=/app
ENV FLASK_ENV=production
ENV NETZDEFENDER_MODE=production

# Health Check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/api/health')" || exit 1

# Benutzer für Sicherheit erstellen
RUN useradd -r -s /bin/false netzdefender
RUN chown -R netzdefender:netzdefender /app
USER netzdefender

# Startbefehl
CMD ["python", "main.py"]
