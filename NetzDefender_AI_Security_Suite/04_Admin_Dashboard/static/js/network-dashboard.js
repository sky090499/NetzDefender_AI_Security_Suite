// Globale Variablen
let trafficChart, connectionsChart;
let trafficData = {
    labels: [],
    sent: [],
    received: []
};

// Initialisierung beim Laden der Seite
document.addEventListener('DOMContentLoaded', function() {
    // Initialisiere die Tabs
    initTabs();
    
    // Initialisiere die Diagramme
    initCharts();
    
    // Lade die ersten Daten
    updateDashboard();
    
    // Aktualisiere die Daten alle 5 Sekunden
    setInterval(updateDashboard, 5000);
    
    // Event-Listener für Modals
    setupModals();
    
    // Event-Listener für Buttons
    setupEventListeners();
});

// Tabs initialisieren
function initTabs() {
    const tabs = document.querySelectorAll('.nav-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', function(e) {
            e.preventDefault();
            const tabId = this.getAttribute('data-tab');
            
            // Aktiven Tab aktualisieren
            tabs.forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            
            // Tab-Inhalt anzeigen
            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.add('hidden');
            });
            document.getElementById(`${tabId}-tab`).classList.remove('hidden');
            
            // Tab-spezifische Aktualisierung
            if (tabId === 'vlans') {
                updateVLANs();
            } else if (tabId === 'zones') {
                updateNetworkZones();
            } else if (tabId === 'firewall') {
                updateFirewallRules();
            } else if (tabId === 'nac') {
                updateNACDevices();
            }
        });
    });
}

// Diagramme initialisieren
function initCharts() {
    // Traffic-Diagramm
    const trafficCtx = document.getElementById('trafficChart').getContext('2d');
    trafficChart = new Chart(trafficCtx, {
        type: 'line',
        data: {
            labels: trafficData.labels,
            datasets: [
                {
                    label: 'Gesendet (KB/s)',
                    data: trafficData.sent,
                    borderColor: 'rgb(99, 102, 241)',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    tension: 0.3,
                    fill: true
                },
                {
                    label: 'Empfangen (KB/s)',
                    data: trafficData.received,
                    borderColor: 'rgb(236, 72, 153)',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    tension: 0.3,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: true,
                    text: 'Netzwerkverkehr in KB/s'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'KB/s'
                    }
                }
            }
        }
    });
    
    // Verbindungsdiagramm
    const connectionsCtx = document.getElementById('connectionsChart').getContext('2d');
    connectionsChart = new Chart(connectionsCtx, {
        type: 'doughnut',
        data: {
            labels: ['TCP', 'UDP', 'Andere'],
            datasets: [{
                data: [0, 0, 0],
                backgroundColor: [
                    'rgb(99, 102, 241)',
                    'rgb(236, 72, 153)',
                    'rgb(156, 163, 175)'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: true,
                    text: 'Aktive Verbindungen nach Typ'
                }
            }
        }
    });
}

// Event-Listener für Buttons einrichten
function setupEventListeners() {
    // VLAN-Buttons
    document.getElementById('add-vlan-btn').addEventListener('click', showVLANModal);
    document.getElementById('cancel-vlan').addEventListener('click', hideVLANModal);
    document.getElementById('vlan-form').addEventListener('submit', handleVLANSubmit);
    
    // Netzwerkzonen-Buttons
    document.getElementById('add-zone-btn').addEventListener('click', showZoneModal);
    
    // Firewall-Buttons
    document.getElementById('add-rule-btn').addEventListener('click', showFirewallRuleModal);
}

// Dashboard aktualisieren
function updateDashboard() {
    updateNetworkStats();
    updateLastUpdated();
}

// Netzwerkstatistiken aktualisieren
function updateNetworkStats() {
    fetch('/api/network/stats')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'ok') {
                updateTrafficChart(data.stats);
                updateConnectionsChart(data.stats);
                updateNetworkOverview(data.stats);
            }
        });
}

// Traffic-Diagramm aktualisieren
function updateTrafficChart(stats) {
    const now = new Date().toLocaleTimeString();
    
    // Füge neue Datenpunkte hinzu (max. 10 anzeigen)
    if (trafficData.labels.length >= 10) {
        trafficData.labels.shift();
        trafficData.sent.shift();
        trafficData.received.shift();
    }
    
    trafficData.labels.push(now);
    
    // Berechne die Gesamtbandbreite aller Schnittstellen
    let totalSent = 0;
    let totalRecv = 0;
    
    Object.values(stats.bandwidth || {}).forEach(iface => {
        totalSent += iface.bytes_sent_per_sec || 0;
        totalRecv += iface.bytes_recv_per_sec || 0;
    });
    
    // Konvertiere Bytes in KB/s
    trafficData.sent.push(Math.round((totalSent / 1024) * 100) / 100);
    trafficData.received.push(Math.round((totalRecv / 1024) * 100) / 100);
    
    // Aktualisiere das Diagramm
    trafficChart.data.labels = trafficData.labels;
    trafficChart.data.datasets[0].data = trafficData.sent;
    trafficChart.data.datasets[1].data = trafficData.received;
    trafficChart.update();
}

// Verbindungsdiagramm aktualisieren
function updateConnectionsChart(stats) {
    const connections = stats.connections || [];
    const tcpCount = connections.filter(c => c.type === 'TCP').length;
    const udpCount = connections.filter(c => c.type === 'UDP').length;
    const otherCount = connections.length - tcpCount - udpCount;
    
    connectionsChart.data.datasets[0].data = [tcpCount, udpCount, otherCount];
    connectionsChart.update();
}

// Netzwerk-Übersicht aktualisieren
function updateNetworkOverview(stats) {
    // Aktive Schnittstellen
    const activeInterfaces = Object.values(stats.interfaces || {}).filter(i => i.is_up).length;
    document.getElementById('active-interfaces').textContent = activeInterfaces;
    
    // Aktive Verbindungen
    const totalConnections = stats.connections ? stats.connections.length : 0;
    document.getElementById('active-connections').textContent = totalConnections;
    
    // Letzte Ereignisse
    updateNetworkEvents();
    
    // Aktualisiere die Zähler in der Navigationsleiste
    updateNavCounters(stats);
}

// Navigationszähler aktualisieren
function updateNavCounters(stats) {
    // Aktive Firewall-Regeln
    const activeRules = stats.firewall_rules ? 
        stats.firewall_rules.filter(rule => rule.is_active).length : 0;
    document.getElementById('active-rules').textContent = activeRules;
    
    // Authentifizierte Geräte
    const authDevices = stats.nac_devices ? 
        stats.nac_devices.filter(device => device.auth_status === 'AUTHENTICATED').length : 0;
    document.getElementById('authenticated-devices').textContent = authDevices;
}

// Letzte Aktualisierung anzeigen
function updateLastUpdated() {
    const now = new Date();
    document.getElementById('last-updated').textContent = `Zuletzt aktualisiert: ${now.toLocaleTimeString()}`;
}

// Hilfsfunktion zum Formatieren von Zeitstempeln
function formatTimestamp(timestamp) {
    if (!timestamp) return '';
    
    const date = new Date(timestamp);
    return date.toLocaleString();
}

// Benachrichtigung anzeigen
function showNotification(message, type = 'info') {
    // Hier könnte eine Benachrichtigungskomponente implementiert werden
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // Einfache Browser-Benachrichtigung als Fallback
    const notification = document.createElement('div');
    notification.className = `fixed bottom-4 right-4 px-4 py-2 rounded-md shadow-lg text-white ${
        type === 'error' ? 'bg-red-500' : 
        type === 'success' ? 'bg-green-500' : 'bg-blue-500'
    }`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Nach 5 Sekunden ausblenden
    setTimeout(() => {
        notification.classList.add('opacity-0', 'transition-opacity', 'duration-500');
        setTimeout(() => {
            notification.remove();
        }, 500);
    }, 3000);
}

// Weitere Funktionen werden in separaten Dateien geladen

// Lade die zusätzlichen JavaScript-Module
function loadModules() {
    // Lade die VLAN-Funktionalität
    const vlanScript = document.createElement('script');
    vlanScript.src = '/static/js/network/vlans.js';
    document.head.appendChild(vlanScript);
    
    // Lade die Netzwerkzonen-Funktionalität
    const zonesScript = document.createElement('script');
    zonesScript.src = '/static/js/network/zones.js';
    document.head.appendChild(zonesScript);
    
    // Lade die Firewall-Funktionalität
    const firewallScript = document.createElement('script');
    firewallScript.src = '/static/js/network/firewall.js';
    document.head.appendChild(firewallScript);
    
    // Lade die NAC-Funktionalität
    const nacScript = document.createElement('script');
    nacScript.src = '/static/js/network/nac.js';
    document.head.appendChild(nacScript);
}

// Starte das Laden der Module
loadModules();
