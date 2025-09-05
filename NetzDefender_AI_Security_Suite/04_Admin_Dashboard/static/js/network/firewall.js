// Firewall-Management-Funktionen

// Firewall-Regeln aktualisieren
function updateFirewallRules() {
    fetch('/api/network/firewall/rules')
        .then(response => response.json())
        .then(rules => {
            const rulesList = document.getElementById('firewall-rules-list');
            
            if (rules.length === 0) {
                rulesList.innerHTML = `
                    <tr>
                        <td colspan="8" class="px-6 py-4 text-center text-gray-500">
                            Keine Firewall-Regeln gefunden. Klicken Sie auf "Neue Regel" um eine zu erstellen.
                        </td>
                    </tr>
                `;
                return;
            }
            
            rulesList.innerHTML = '';
            
            // Lade die Zonen für die Anzeige
            Promise.all([
                fetch('/api/network/zones').then(res => res.json()),
                rules
            ]).then(([zones, rules]) => {
                const zoneMap = new Map();
                zones.forEach(zone => zoneMap.set(zone.id, zone.name));
                
                rules.forEach(rule => {
                    const ruleRow = document.createElement('tr');
                    ruleRow.className = 'hover:bg-gray-50';
                    
                    ruleRow.innerHTML = `
                        <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            ${rule.name}
                            ${rule.description ? `<p class="text-xs text-gray-400">${rule.description}</p>` : ''}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            ${rule.source_zone_id ? (zoneMap.get(rule.source_zone_id) || 'Unbekannt') : 'Alle'}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            ${rule.dest_zone_id ? (zoneMap.get(rule.dest_zone_id) || 'Unbekannt') : 'Alle'}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            ${rule.protocol || 'Alle'}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            ${rule.port_range || 'Alle'}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                                ${rule.action === 'ALLOW' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}">
                                ${rule.action === 'ALLOW' ? 'Erlauben' : 'Verweigern'}
                            </span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                                ${rule.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}">
                                ${rule.is_active ? 'Aktiv' : 'Inaktiv'}
                            </span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                            <button class="text-indigo-600 hover:text-indigo-900 mr-3 edit-rule" data-id="${rule.id}">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="text-red-600 hover:text-red-900 delete-rule" data-id="${rule.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    `;
                    
                    rulesList.appendChild(ruleRow);
                });
                
                // Event-Listener für die Bearbeiten- und Löschen-Buttons
                document.querySelectorAll('.edit-rule').forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        e.stopPropagation();
                        const ruleId = btn.getAttribute('data-id');
                        editFirewallRule(ruleId);
                    });
                });
                
                document.querySelectorAll('.delete-rule').forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        e.stopPropagation();
                        const ruleId = btn.getAttribute('data-id');
                        if (confirm('Möchten Sie diese Firewall-Regel wirklich löschen?')) {
                            deleteFirewallRule(ruleId);
                        }
                    });
                });
            });
        });
}

// Firewall-Regel-Modal anzeigen
function showFirewallRuleModal(rule = null) {
    const modal = document.getElementById('firewall-rule-modal');
    const title = document.getElementById('firewall-rule-modal-title');
    
    // Lade die verfügbaren Zonen für die Auswahllisten
    fetch('/api/network/zones')
        .then(response => response.json())
        .then(zones => {
            const sourceZoneSelect = document.getElementById('rule-source-zone');
            const destZoneSelect = document.getElementById('rule-dest-zone');
            
            // Füge die Standardoptionen hinzu
            sourceZoneSelect.innerHTML = '<option value="">Alle Zonen</option>';
            destZoneSelect.innerHTML = '<option value="">Alle Zonen</option>';
            
            // Füge die Zonen zu den Auswahllisten hinzu
            zones.forEach(zone => {
                const sourceOption = document.createElement('option');
                sourceOption.value = zone.id;
                sourceOption.textContent = zone.name;
                sourceZoneSelect.appendChild(sourceOption.cloneNode(true));
                
                const destOption = sourceOption.cloneNode(true);
                destZoneSelect.appendChild(destOption);
            });
            
            if (rule) {
                // Bearbeitungsmodus
                title.textContent = 'Firewall-Regel bearbeiten';
                document.getElementById('rule-id').value = rule.id;
                document.getElementById('rule-name').value = rule.name;
                document.getElementById('rule-description').value = rule.description || '';
                document.getElementById('rule-source-zone').value = rule.source_zone_id || '';
                document.getElementById('rule-dest-zone').value = rule.dest_zone_id || '';
                document.getElementById('rule-protocol').value = rule.protocol || '';
                document.getElementById('rule-port-range').value = rule.port_range || '';
                document.getElementById('rule-action').value = rule.action || 'ALLOW';
                document.getElementById('rule-priority').value = rule.priority || 100;
                document.getElementById('rule-status').value = rule.is_active ? 'active' : 'inactive';
            } else {
                // Neue Regel
                title.textContent = 'Neue Firewall-Regel hinzufügen';
                document.getElementById('firewall-rule-form').reset();
                document.getElementById('rule-id').value = '';
                document.getElementById('rule-action').value = 'ALLOW';
                document.getElementById('rule-priority').value = '100';
                document.getElementById('rule-status').value = 'active';
            }
            
            // Modal anzeigen
            document.getElementById('modal-overlay').classList.remove('hidden');
            modal.classList.remove('hidden');
        });
}

// Firewall-Regel-Modal ausblenden
function hideFirewallRuleModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('firewall-rule-modal').classList.add('hidden');
}

// Firewall-Regel-Formular verarbeiten
function handleFirewallRuleSubmit(e) {
    e.preventDefault();
    
    const formData = {
        name: document.getElementById('rule-name').value,
        description: document.getElementById('rule-description').value,
        source_zone_id: document.getElementById('rule-source-zone').value || null,
        dest_zone_id: document.getElementById('rule-dest-zone').value || null,
        protocol: document.getElementById('rule-protocol').value || null,
        port_range: document.getElementById('rule-port-range').value || null,
        action: document.getElementById('rule-action').value,
        priority: parseInt(document.getElementById('rule-priority').value) || 100,
        is_active: document.getElementById('rule-status').value === 'active'
    };
    
    const ruleId = document.getElementById('rule-id').value;
    const method = ruleId ? 'PUT' : 'POST';
    const url = ruleId ? `/api/network/firewall/rules/${ruleId}` : '/api/network/firewall/rules';
    
    fetch(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            hideFirewallRuleModal();
            updateFirewallRules();
            showNotification('Firewall-Regel erfolgreich gespeichert', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Speichern der Firewall-Regel');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Speichern der Firewall-Regel', 'error');
    });
}

// Firewall-Regel bearbeiten
function editFirewallRule(ruleId) {
    fetch(`/api/network/firewall/rules/${ruleId}`)
        .then(response => response.json())
        .then(rule => {
            showFirewallRuleModal(rule);
        })
        .catch(error => {
            console.error('Fehler beim Laden der Firewall-Regel:', error);
            showNotification('Fehler beim Laden der Firewall-Regel', 'error');
        });
}

// Firewall-Regel löschen
function deleteFirewallRule(ruleId) {
    fetch(`/api/network/firewall/rules/${ruleId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            updateFirewallRules();
            showNotification('Firewall-Regel erfolgreich gelöscht', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Löschen der Firewall-Regel');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Löschen der Firewall-Regel', 'error');
    });
}

// Event-Listener für das Firewall-Regel-Formular
if (document.getElementById('firewall-rule-form')) {
    document.getElementById('firewall-rule-form').addEventListener('submit', handleFirewallRuleSubmit);
    document.getElementById('cancel-firewall-rule').addEventListener('click', hideFirewallRuleModal);
}

// Event-Listener für den "Neue Regel"-Button
if (document.getElementById('add-rule-btn')) {
    document.getElementById('add-rule-btn').addEventListener('click', () => showFirewallRuleModal());
}
