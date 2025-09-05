// Aktualisiere Statistiken
function updateStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            document.getElementById('total-requests').textContent = data.total_requests.toLocaleString();
            document.getElementById('attack-count').textContent = data.attack_attempts.toLocaleString();
            
            const attackTypes = Object.entries(data.attack_types)
                .map(([type, count]) => `${type}: ${count}`)
                .join(' | ');
            document.getElementById('attack-types').textContent = attackTypes || 'Keine Angriffe erkannt';
        })
        .catch(error => console.error('Fehler beim Abrufen der Statistiken:', error));
}

// Daten für verschiedene Angriffsarten
const attackData = {
    'SQL Injection': {
        color: 'bg-red-100 text-red-800',
        description: 'SQL Injection: Versuch, schädlichen SQL-Code in Datenbankabfragen einzuschleusen, um unbefugten Zugriff auf Daten zu erhalten.'
    },
    'XSS': {
        color: 'bg-orange-100 text-orange-800',
        description: 'Cross-Site Scripting (XSS): Ein Angreifer fügt bösartige Skripte in vertrauenswürdige Websites ein, die dann im Browser von Benutzern ausgeführt werden.'
    },
    'Path Traversal': {
        color: 'bg-amber-100 text-amber-800',
        description: 'Path Traversal: Versuch, auf Dateien oder Verzeichnisse zuzugreifen, auf die normalerweise kein Zugriff bestehen sollte, durch Manipulation von Dateipfaden.'
    },
    'normal': {
        color: 'bg-green-100 text-green-800',
        description: 'Normaler Traffic: Keine Bedrohung erkannt.'
    }
};

// Hilfsfunktion zum Erstellen von Tooltips
function createTooltip(text) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip-content hidden absolute z-50 w-64 p-2 -mt-2 text-sm text-white bg-gray-900 rounded shadow-lg';
    tooltip.textContent = text;
    return tooltip;
}

// Simuliere einen Angriff
function simulateAttack() {
    const attacks = [
        { type: 'SQL Injection', path: '/login.php', payload: "' OR '1'='1", severity: 0.9 },
        { type: 'XSS', path: '/search', payload: "<script>alert('XSS')</script>", severity: 0.8 },
        { type: 'Path Traversal', path: '/admin', payload: "../etc/passwd", severity: 0.85 }
    ];
    
    const attack = attacks[Math.floor(Math.random() * attacks.length)];
    
    fetch('/api/simulate_attack', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(attack)
    })
    .then(response => response.json())
    .then(data => {
        console.log('Angriff simuliert:', data);
        // Sofortige Aktualisierung der Anzeige
        updateStats();
        updateLog();
    })
    .catch(error => console.error('Fehler beim Simulieren des Angriffs:', error));
}

// Aktualisiere Log-Tabelle
function updateLog() {
    fetch('/api/attack_log')
        .then(response => response.json())
        .then(entries => {
            const tbody = document.getElementById('log-entries');
            
            if (entries.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="4" class="px-6 py-4 text-center text-sm text-gray-500">
                            Keine Angriffe erkannt
                        </td>
                    </tr>`;
                return;
            }
            
            let html = '';
            entries.forEach(entry => {
                const isAttack = entry.severity > 0;
                const severity = isAttack ? entry.severity : 0;
                const type = isAttack ? entry.type : 'Normaler Traffic';
                
                // Hole die Angriffsdaten
                const attackInfo = attackData[type] || { color: 'bg-gray-100 text-gray-800', description: 'Unbekannter Angriffstyp' };
                const typeClass = attackInfo.color;
                
                // Bestimme die Textfarbe basierend auf dem Schweregrad
                let severityTextClass = '';
                if (isAttack) {
                    severityTextClass = severity > 0.8 ? 'text-red-600 font-bold' : 
                                     severity > 0.5 ? 'text-orange-500' : 'text-yellow-500';
                } else {
                    severityTextClass = 'text-green-600';
                    typeClass = attackColors['normal'];
                }
                
                // Kürze zu lange Pfade und Payloads
                const shortPath = entry.path.length > 30 
                    ? entry.path.substring(0, 30) + '...' 
                    : entry.path;
                    
                const shortPayload = entry.payload && entry.payload.length > 30 
                    ? entry.payload.substring(0, 30) + '...' 
                    : entry.payload || '';
                
                html += `
                <tr class="hover:bg-gray-50 ${isAttack ? 'bg-red-50' : 'bg-green-50'}">
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        ${entry.timestamp}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm font-medium ${severityTextClass} relative group">
                        <span class="attack-type cursor-help border-b border-dotted border-gray-400">
                            ${type}
                            <div class="tooltip-content hidden group-hover:block absolute z-50 w-64 p-2 -mt-2 text-sm text-white bg-gray-900 rounded shadow-lg">
                                ${attackInfo.description}
                            </div>
                        </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500" title="${entry.path}">
                        ${shortPath}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                        <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${typeClass}">
                            ${isAttack ? `${Math.round(severity * 100)}%` : 'Sicher'}
                        </span>
                    </td>
                </tr>`;
            });
            
            tbody.innerHTML = html;
        })
        .catch(error => console.error('Fehler beim Abrufen des Logs:', error));
}

// Event-Listener für den Simulator-Button
document.addEventListener('DOMContentLoaded', () => {
    const simulateBtn = document.getElementById('simulateAttack');
    if (simulateBtn) {
        simulateBtn.addEventListener('click', simulateAttack);
    }
    
    // Starte Live-Updates
    startLiveUpdates();
});

// Starte Live-Updates
function startLiveUpdates() {
    // Sofortige erste Aktualisierung
    updateStats();
    updateLog();
    
    // Aktualisiere kontinuierlich
    setInterval(updateStats, 1500);
    setInterval(updateLog, 1500);
    
    // Scroll zum neuesten Eintrag
    const scrollToBottom = () => {
        const logContainer = document.querySelector('.overflow-y-auto');
        if (logContainer) {
            logContainer.scrollTop = logContainer.scrollHeight;
        }
    };
    
    // Scroll alle 500ms, wenn neue Einträge vorhanden sind
    let lastLogCount = 0;
    setInterval(() => {
        const currentLogCount = document.querySelectorAll('#log-entries tr').length;
        if (currentLogCount > lastLogCount) {
            scrollToBottom();
            lastLogCount = currentLogCount;
        }
    }, 500);
}

// Starte die Aktualisierungen, sobald die Seite geladen ist
document.addEventListener('DOMContentLoaded', startLiveUpdates);
