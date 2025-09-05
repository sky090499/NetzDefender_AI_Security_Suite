// Network Access Control (NAC) Funktionen

// NAC-Geräte aktualisieren
function updateNACDevices() {
    fetch('/api/network/nac/devices')
        .then(response => response.json())
        .then(devices => {
            const nacDevicesList = document.getElementById('nac-devices-list');
            
            if (devices.length === 0) {
                nacDevicesList.innerHTML = `
                    <tr>
                        <td colspan="6" class="px-6 py-4 text-center text-gray-500">
                            Keine NAC-Geräte gefunden.
                        </td>
                    </tr>
                `;
                return;
            }
            
            nacDevicesList.innerHTML = '';
            
            // Lade die VLAN-Informationen für die Anzeige
            fetch('/api/network/vlans')
                .then(response => response.json())
                .then(vlans => {
                    const vlanMap = new Map();
                    vlans.forEach(vlan => vlanMap.set(vlan.id, vlan.name));
                    
                    devices.forEach(device => {
                        const deviceRow = document.createElement('tr');
                        deviceRow.className = 'hover:bg-gray-50';
                        
                        // Formatierung der MAC-Adresse
                        const formattedMac = formatMacAddress(device.mac_address);
                        
                        deviceRow.innerHTML = `
                            <td class="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-900">
                                ${formattedMac}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                ${device.username || 'Unbekannt'}
                                ${device.device_id ? `<p class="text-xs text-gray-400">${device.device_id}</p>` : ''}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                ${device.ip_address || 'Nicht verbunden'}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                ${device.vlan_id ? (vlanMap.get(device.vlan_id) || 'Unbekannt') : 'Kein VLAN'}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                                    ${device.auth_status === 'AUTHENTICATED' ? 'bg-green-100 text-green-800' : 
                                      device.auth_status === 'PENDING' ? 'bg-yellow-100 text-yellow-800' : 
                                      'bg-red-100 text-red-800'}">
                                    ${getAuthStatusText(device.auth_status)}
                                </span>
                                ${device.auth_method ? `<p class="text-xs text-gray-400 mt-1">${device.auth_method}</p>` : ''}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                ${formatTimestamp(device.last_seen) || 'Nie'}
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                                <button class="text-indigo-600 hover:text-indigo-900 mr-3 edit-device" data-mac="${device.mac_address}">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button class="text-red-600 hover:text-red-900 block-device" data-mac="${device.mac_address}">
                                    <i class="fas fa-ban"></i>
                                </button>
                            </td>
                        `;
                        
                        nacDevicesList.appendChild(deviceRow);
                    });
                    
                    // Event-Listener für die Aktionen
                    document.querySelectorAll('.edit-device').forEach(btn => {
                        btn.addEventListener('click', (e) => {
                            e.stopPropagation();
                            const macAddress = btn.getAttribute('data-mac');
                            editNACDevice(macAddress);
                        });
                    });
                    
                    document.querySelectorAll('.block-device').forEach(btn => {
                        btn.addEventListener('click', (e) => {
                            e.stopPropagation();
                            const macAddress = btn.getAttribute('data-mac');
                            if (confirm('Möchten Sie dieses Gerät wirklich blockieren?')) {
                                blockNACDevice(macAddress);
                            }
                        });
                    });
                });
        });
}

// NAC-Gerät bearbeiten
function editNACDevice(macAddress) {
    fetch(`/api/network/nac/devices/${encodeURIComponent(macAddress)}`)
        .then(response => response.json())
        .then(device => {
            showNACDeviceModal(device);
        })
        .catch(error => {
            console.error('Fehler beim Laden des NAC-Geräts:', error);
            showNotification('Fehler beim Laden des NAC-Geräts', 'error');
        });
}

// NAC-Gerät blockieren
function blockNACDevice(macAddress) {
    fetch(`/api/network/nac/devices/${encodeURIComponent(macAddress)}/block`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            updateNACDevices();
            showNotification('Gerät wurde blockiert', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Blockieren des Geräts');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Blockieren des Geräts', 'error');
    });
}

// NAC-Gerät-Modal anzeigen
function showNACDeviceModal(device = null) {
    const modal = document.getElementById('nac-device-modal');
    const title = document.getElementById('nac-device-modal-title');
    
    // Lade die verfügbaren VLANs für die Auswahlliste
    fetch('/api/network/vlans')
        .then(response => response.json())
        .then(vlans => {
            const vlanSelect = document.getElementById('device-vlan');
            vlanSelect.innerHTML = '<option value="">Standard-VLAN</option>';
            
            vlans.forEach(vlan => {
                const option = document.createElement('option');
                option.value = vlan.id;
                option.textContent = `${vlan.name} (${vlan.vlan_id})`;
                vlanSelect.appendChild(option);
            });
            
            if (device) {
                // Bearbeitungsmodus
                title.textContent = 'NAC-Gerät verwalten';
                document.getElementById('device-mac').value = device.mac_address || '';
                document.getElementById('device-username').value = device.username || '';
                document.getElementById('device-description').value = device.description || '';
                document.getElementById('device-vlan').value = device.vlan_id || '';
                document.getElementById('device-auth-method').value = device.auth_method || 'MAC_AUTH';
                document.getElementById('device-status').value = device.auth_status || 'PENDING';
                
                // Deaktiviere die MAC-Adress-Eingabe im Bearbeitungsmodus
                document.getElementById('device-mac').disabled = true;
            } else {
                // Neues Gerät
                title.textContent = 'Neues NAC-Gerät hinzufügen';
                document.getElementById('nac-device-form').reset();
                document.getElementById('device-mac').disabled = false;
                document.getElementById('device-status').value = 'AUTHENTICATED';
                document.getElementById('device-auth-method').value = 'MAC_AUTH';
            }
            
            // Modal anzeigen
            document.getElementById('modal-overlay').classList.remove('hidden');
            modal.classList.remove('hidden');
        });
}

// NAC-Gerät-Modal ausblenden
function hideNACDeviceModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('nac-device-modal').classList.add('hidden');
}

// NAC-Gerät-Formular verarbeiten
function handleNACDeviceSubmit(e) {
    e.preventDefault();
    
    const formData = {
        mac_address: document.getElementById('device-mac').value,
        username: document.getElementById('device-username').value,
        description: document.getElementById('device-description').value,
        vlan_id: document.getElementById('device-vlan').value || null,
        auth_method: document.getElementById('device-auth-method').value,
        auth_status: document.getElementById('device-status').value
    };
    
    const macAddress = formData.mac_address;
    const method = 'PUT'; // Immer PUT für Erstellen und Aktualisieren verwenden
    const url = `/api/network/nac/devices/${encodeURIComponent(macAddress)}`;
    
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
            hideNACDeviceModal();
            updateNACDevices();
            showNotification('NAC-Gerät erfolgreich gespeichert', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Speichern des NAC-Geräts');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Speichern des NAC-Geräts', 'error');
    });
}

// NAC-Statistiken aktualisieren
function updateNACStats() {
    fetch('/api/network/nac/stats')
        .then(response => response.json())
        .then(stats => {
            document.getElementById('nac-total-devices').textContent = stats.total_devices || 0;
            document.getElementById('nac-authenticated').textContent = stats.authenticated || 0;
            document.getElementById('nac-pending').textContent = stats.pending || 0;
            document.getElementById('nac-blocked').textContent = stats.blocked || 0;
        });
}

// Hilfsfunktion zur Formatierung der MAC-Adresse
function formatMacAddress(mac) {
    if (!mac) return '';
    // Entferne alle nicht alphanumerischen Zeichen und konvertiere zu Großbuchstaben
    const cleaned = mac.replace(/[^0-9A-Fa-f]/g, '').toUpperCase();
    // Füge Doppelpunkte nach je 2 Zeichen ein
    return cleaned.match(/.{1,2}/g)?.join(':') || mac;
}

// Hilfsfunktion zur Übersetzung des Authentifizierungsstatus
function getAuthStatusText(status) {
    const statusMap = {
        'AUTHENTICATED': 'Authentifiziert',
        'PENDING': 'Ausstehend',
        'BLOCKED': 'Gesperrt',
        'REJECTED': 'Abgelehnt'
    };
    return statusMap[status] || status || 'Unbekannt';
}

// Event-Listener für das NAC-Gerät-Formular
if (document.getElementById('nac-device-form')) {
    document.getElementById('nac-device-form').addEventListener('submit', handleNACDeviceSubmit);
    document.getElementById('cancel-nac-device').addEventListener('click', hideNACDeviceModal);
}

// Event-Listener für den "Neues Gerät"-Button
if (document.getElementById('add-nac-device-btn')) {
    document.getElementById('add-nac-device-btn').addEventListener('click', () => showNACDeviceModal());
}

// Event-Listener für den "Aktualisieren"-Button
if (document.getElementById('refresh-nac-devices')) {
    document.getElementById('refresh-nac-devices').addEventListener('click', updateNACDevices);
}

// Initialisierung der NAC-Komponente
function initNAC() {
    // Aktualisiere die Geräteliste und Statistiken beim Start
    updateNACDevices();
    updateNACStats();
    
    // Aktualisiere die Geräteliste alle 30 Sekunden
    setInterval(() => {
        updateNACDevices();
        updateNACStats();
    }, 30000);
}

// Starte die NAC-Initialisierung, wenn die Seite geladen ist
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initNAC);
} else {
    initNAC();
}
