# NetzDefender AI - System Übersicht

## 🎯 Was ist NetzDefender AI?

NetzDefender AI ist eine intelligente Netzwerk-Sicherheitslösung mit KI-basierter Angriffserkennung, automatischer Blacklist-Verwaltung und Multi-Server-Architektur.

## 📋 Verfügbare Editionen

### 🏠 HOME Edition (29€/Jahr)
- **Geräte**: Bis zu 10
- **Features**: Basis KI-Erkennung, Logging, Email-Alerts
- **Zielgruppe**: Privatnutzer, kleine Büros

### 🏢 BUSINESS Edition (199€/Monat)
- **Geräte**: Bis zu 1.000
- **Features**: Erweiterte KI, API-Zugang, Compliance-Reports
- **Zielgruppe**: KMU, mittlere Unternehmen

### 🏭 ENTERPRISE Edition (1.999€/Monat)
- **Geräte**: Unbegrenzt
- **Features**: VPN, Backups, White-Label, 24/7 Support
- **Zielgruppe**: Große Unternehmen, Konzerne

## 🔧 System-Komponenten

### Core System (01_Core_System/)
- **main.py**: Hauptanwendung
- **core/**: KI-Erkennung, Netzwerk-Monitor, Alerts
- **api/**: REST API für externe Integration
- **utils/**: Logging, Helper-Funktionen

### Multi-Server AI (03_Multi_Server_AI/)
- **Live Server**: Produktions-Schutz
- **Training Server**: KI-Lernen mit Datenfilter
- **Test Server**: Modell-Validierung
- **Sync Manager**: Automatische Model-Updates

### Admin Dashboard (04_Admin_Dashboard/)
- **Zentrale Verwaltung**: Alle Server überwachen
- **Real-time Alerts**: Sofortige Benachrichtigungen
- **Performance Metrics**: System-Leistung verfolgen

## 🚀 Schnellstart

```batch
# Alle Editionen installieren
cd 08_Installation
Quick_Install.bat

# Einzelne Edition starten
START_NETZDEFENDER.bat
```

## 📊 System-Modi

- **Live**: Produktions-Modus für echten Schutz
- **Training**: KI lernt neue Angriffsmuster
- **Test**: Validierung neuer Modelle
- **Hybrid**: Live + Training gleichzeitig
- **Offline**: Lokaler Betrieb ohne Internet
