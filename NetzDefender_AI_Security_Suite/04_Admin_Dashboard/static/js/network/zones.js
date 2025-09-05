// Netzwerkzonen-Management-Funktionen

// Netzwerkzonen aktualisieren
function updateNetworkZones() {
    const zonesList = document.getElementById('zones-list');
    
    // Ladeanzeige anzeigen
    zonesList.innerHTML = `
        <tr>
            <td colspan="5" class="px-6 py-4 text-center text-gray-500">
                <i class="fas fa-circle-notch fa-spin mr-2"></i> Lade Netzwerkzonen...
            </td>
        </tr>
    `;
    
    // Zuerst die VLANs laden, um die Zuordnung zu ermöglichen
    Promise.all([
        fetch('/api/network/vlans').then(res => res.json()),
        fetch('/api/network/zones').then(res => res.json())
    ])
    .then(([vlans, zones]) => {
        if (zones.length === 0) {
            zonesList.innerHTML = `
                <tr>
                    <td colspan="5" class="px-6 py-4 text-center text-gray-500">
                        Keine Netzwerkzonen gefunden. Klicken Sie auf "Neue Zone" um eine zu erstellen.
                    </td>
                </tr>
            `;
            return;
        }
        
        // Erstelle eine Map für die VLAN-Namen
        const vlanMap = new Map();
        vlans.forEach(vlan => vlanMap.set(vlan.id, vlan));
        
        // Leere die Tabelle
        zonesList.innerHTML = '';
        
        // Füge jede Zone zur Tabelle hinzu
        zones.forEach(zone => {
            const zoneRow = document.createElement('tr');
            zoneRow.className = 'hover:bg-gray-50';
            
            // Bestimme den VLAN-Namen
            let vlanName = 'Kein VLAN';
            let vlanIdDisplay = '';
            
            if (zone.vlan_id) {
                const vlan = vlanMap.get(zone.vlan_id);
                vlanName = vlan ? vlan.name : 'Unbekanntes VLAN';
                vlanIdDisplay = vlan ? ` (ID: ${vlan.vlan_id})` : '';
            }
            
            zoneRow.innerHTML = `
                <td class="px-6 py-4 whitespace-nowrap">
                    <div class="text-sm font-medium text-gray-900">${zone.name}</div>
                    ${zone.description ? `<div class="text-xs text-gray-500">${zone.description}</div>` : ''}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    <div>${zone.ip_range}</div>
                    <div class="text-xs text-gray-400">${zone.subnet_mask || 'Keine Subnetzmaske'}</div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    <div>${vlanName}${vlanIdDisplay}</div>
                    ${zone.gateway ? `<div class="text-xs text-gray-400">Gateway: ${zone.gateway}</div>` : ''}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                    <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                        ${zone.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}">
                        ${zone.is_active ? 'Aktiv' : 'Inaktiv'}
                    </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <button class="text-indigo-600 hover:text-indigo-900 mr-3 edit-zone" data-id="${zone.id}">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="text-red-600 hover:text-red-900 delete-zone" data-id="${zone.id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            `;
            
            // Füge Event-Listener für die Buttons hinzu
            zoneRow.querySelector('.edit-zone').addEventListener('click', (e) => {
                e.stopPropagation();
                editZone(zone.id);
            });
            
            zoneRow.querySelector('.delete-zone').addEventListener('click', (e) => {
                e.stopPropagation();
                if (confirm('Möchten Sie diese Netzwerkzone wirklich löschen? Diese Aktion kann nicht rückgängig gemacht werden.')) {
                    deleteZone(zone.id);
                }
            });
            
            zonesList.appendChild(zoneRow);
        });
    })
    .catch(error => {
        console.error('Fehler beim Laden der Netzwerkzonen:', error);
        zonesList.innerHTML = `
            <tr>
                <td colspan="5" class="px-6 py-4 text-center text-red-600">
                    <i class="fas fa-exclamation-circle mr-2"></i>
                    Fehler beim Laden der Netzwerkzonen. Bitte versuchen Sie es später erneut.
                </td>
            </tr>
        `;
    });
}

// Zone-Modal anzeigen
function showZoneModal(zone = null) {
    const modal = document.getElementById('zone-modal');
    const form = document.getElementById('zone-form');
    const modalTitle = document.getElementById('zone-modal-title');
    const submitBtn = document.getElementById('submit-zone');
    
    // Formular zurücksetzen
    form.reset();
    
    if (zone) {
        // Bearbeitungsmodus
        modalTitle.textContent = 'Netzwerkzone bearbeiten';
        submitBtn.textContent = 'Aktualisieren';
        submitBtn.dataset.mode = 'edit';
        submitBtn.dataset.id = zone.id;
        
        // Formular mit Zonendaten füllen
        document.getElementById('zone-name').value = zone.name || '';
        document.getElementById('zone-description').value = zone.description || '';
        document.getElementById('zone-vlan').value = zone.vlan_id || '';
        document.getElementById('zone-ip-range').value = zone.ip_range || '';
        document.getElementById('zone-gateway').value = zone.gateway || '';
        document.getElementById('zone-subnet').value = zone.subnet_mask || '';
        document.getElementById('zone-active').checked = zone.is_active || false;
    } else {
        // Erstellungsmodus
        modalTitle.textContent = 'Neue Netzwerkzone erstellen';
        submitBtn.textContent = 'Erstellen';
        submitBtn.dataset.mode = 'create';
        delete submitBtn.dataset.id;
    }
    
    // Modal anzeigen
    document.getElementById('modal-overlay').classList.remove('hidden');
    modal.classList.remove('hidden');
}

// Zone-Modal ausblenden
function hideZoneModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('zone-modal').classList.add('hidden');
}

// Zone-Formular verarbeiten
function handleZoneSubmit(e) {
    e.preventDefault();
    
    const form = e.target;
    const formData = new FormData(form);
    const zoneData = {
        name: formData.get('name'),
        description: formData.get('description'),
        vlan_id: formData.get('vlan_id') || null,
        ip_range: formData.get('ip_range'),
        gateway: formData.get('gateway') || null,
        subnet_mask: formData.get('subnet_mask') || null,
        is_active: formData.get('is_active') ? 1 : 0
    };
    
    const submitBtn = document.getElementById('submit-zone');
    const isEditMode = submitBtn.dataset.mode === 'edit';
    const zoneId = submitBtn.dataset.id;
    
    // API-URL und Methode festlegen
    const url = isEditMode ? `/api/network/zones/${zoneId}` : '/api/network/zones';
    const method = isEditMode ? 'PUT' : 'POST';
    
    // Button deaktivieren während der Verarbeitung
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i> Wird gespeichert...';
    
    // API-Anfrage senden
    fetch(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(zoneData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            // Erfolgsmeldung anzeigen
            showNotification(
                isEditMode ? 'Netzwerkzone erfolgreich aktualisiert' : 'Netzwerkzone erfolgreich erstellt',
                'success'
            );
            
            // Modal schließen und Tabelle aktualisieren
            hideZoneModal();
            updateNetworkZones();
        } else {
            throw new Error(data.message || 'Ein unbekannter Fehler ist aufgetreten');
        }
    })
    .catch(error => {
        console.error('Fehler beim Speichern der Netzwerkzone:', error);
        showNotification(
            `Fehler beim Speichern der Netzwerkzone: ${error.message}`,
            'error'
        );
    })
    .finally(() => {
        // Button wieder aktivieren
        submitBtn.disabled = false;
        submitBtn.innerHTML = isEditMode ? 'Aktualisieren' : 'Erstellen';
    });
}

// Zone bearbeiten
function editZone(zoneId) {
    // Lade die Zonendaten von der API
    fetch(`/api/network/zones/${zoneId}`)
        .then(response => response.json())
        .then(zone => {
            showZoneModal(zone);
        })
        .catch(error => {
            console.error('Fehler beim Laden der Zonendaten:', error);
            showNotification('Fehler beim Laden der Zonendaten', 'error');
        });
}

// Zone löschen
function deleteZone(zoneId) {
    if (!confirm('Möchten Sie diese Netzwerkzone wirklich löschen? Diese Aktion kann nicht rückgängig gemacht werden.')) {
        return;
    }
    
    fetch(`/api/network/zones/${zoneId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            showNotification('Netzwerkzone erfolgreich gelöscht', 'success');
            updateNetworkZones();
        } else {
            throw new Error(data.message || 'Fehler beim Löschen der Netzwerkzone');
        }
    })
    .catch(error => {
        console.error('Fehler beim Löschen der Netzwerkzone:', error);
        showNotification(
            `Fehler beim Löschen der Netzwerkzone: ${error.message}`,
            'error'
        );
    });
}

// Event-Listener für das Zone-Formular
if (document.getElementById('zone-form')) {
    document.getElementById('zone-form').addEventListener('submit', handleZoneSubmit);
    document.getElementById('cancel-zone').addEventListener('click', hideZoneModal);
    
    // Event-Listener für den "Neue Zone"-Button
    const addZoneBtn = document.getElementById('add-zone-btn');
    if (addZoneBtn) {
        addZoneBtn.addEventListener('click', () => showZoneModal());
    }
    
    // Event-Listener für das Schließen des Modals
    const modalOverlay = document.getElementById('modal-overlay');
    if (modalOverlay) {
        modalOverlay.addEventListener('click', (e) => {
            if (e.target === modalOverlay) {
                hideZoneModal();
            }
        });
    }
}
