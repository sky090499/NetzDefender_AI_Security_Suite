// VLAN-Management-Funktionen

// VLANs aktualisieren
function updateVLANs() {
    fetch('/api/network/vlans')
        .then(response => response.json())
        .then(vlans => {
            const vlansList = document.getElementById('vlans-list');
            
            if (vlans.length === 0) {
                vlansList.innerHTML = `
                    <tr>
                        <td colspan="5" class="px-6 py-4 text-center text-gray-500">
                            Keine VLANs gefunden. Klicken Sie auf "Neues VLAN" um eines zu erstellen.
                        </td>
                    </tr>
                `;
                return;
            }
            
            vlansList.innerHTML = '';
            
            vlans.forEach(vlan => {
                const vlanRow = document.createElement('tr');
                vlanRow.className = 'hover:bg-gray-50';
                
                vlanRow.innerHTML = `
                    <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        ${vlan.vlan_id}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        ${vlan.name}
                        ${vlan.description ? `<p class="text-xs text-gray-400">${vlan.description}</p>` : ''}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        ${vlan.ip_range || 'Nicht definiert'}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                        <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                            ${vlan.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}">
                            ${vlan.is_active ? 'Aktiv' : 'Inaktiv'}
                        </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button class="text-indigo-600 hover:text-indigo-900 mr-3 edit-vlan" data-id="${vlan.id}">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="text-red-600 hover:text-red-900 delete-vlan" data-id="${vlan.id}">
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                `;
                
                vlansList.appendChild(vlanRow);
            });
            
            // Event-Listener für die Bearbeiten- und Löschen-Buttons
            document.querySelectorAll('.edit-vlan').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    e.stopPropagation();
                    const vlanId = btn.getAttribute('data-id');
                    editVLAN(vlanId);
                });
            });
            
            document.querySelectorAll('.delete-vlan').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    e.stopPropagation();
                    const vlanId = btn.getAttribute('data-id');
                    if (confirm('Möchten Sie dieses VLAN wirklich löschen?')) {
                        deleteVLAN(vlanId);
                    }
                });
            });
        });
}

// VLAN-Modal anzeigen
function showVLANModal(vlan = null) {
    const modal = document.getElementById('vlan-modal');
    const title = document.getElementById('vlan-modal-title');
    const form = document.getElementById('vlan-form');
    
    if (vlan) {
        // Bearbeitungsmodus
        title.textContent = 'VLAN bearbeiten';
        document.getElementById('vlan-id').value = vlan.id;
        document.getElementById('vlan-name').value = vlan.name;
        document.getElementById('vlan-id-input').value = vlan.vlan_id;
        document.getElementById('vlan-status').value = vlan.is_active ? 'active' : 'inactive';
        document.getElementById('vlan-description').value = vlan.description || '';
        document.getElementById('vlan-ip-range').value = vlan.ip_range || '';
        document.getElementById('vlan-gateway').value = vlan.gateway || '';
        document.getElementById('vlan-subnet').value = vlan.subnet_mask || '255.255.255.0';
    } else {
        // Neues VLAN
        title.textContent = 'Neues VLAN hinzufügen';
        form.reset();
        document.getElementById('vlan-id').value = '';
        document.getElementById('vlan-status').value = 'active';
        document.getElementById('vlan-subnet').value = '255.255.255.0';
    }
    
    // Modal anzeigen
    document.getElementById('modal-overlay').classList.remove('hidden');
    modal.classList.remove('hidden');
}

// VLAN-Modal ausblenden
function hideVLANModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('vlan-modal').classList.add('hidden');
}

// VLAN-Formular verarbeiten
function handleVLANSubmit(e) {
    e.preventDefault();
    
    const formData = {
        name: document.getElementById('vlan-name').value,
        vlan_id: parseInt(document.getElementById('vlan-id-input').value),
        is_active: document.getElementById('vlan-status').value === 'active',
        description: document.getElementById('vlan-description').value,
        ip_range: document.getElementById('vlan-ip-range').value,
        gateway: document.getElementById('vlan-gateway').value,
        subnet_mask: document.getElementById('vlan-subnet').value
    };
    
    const vlanId = document.getElementById('vlan-id').value;
    const method = vlanId ? 'PUT' : 'POST';
    const url = vlanId ? `/api/network/vlans/${vlanId}` : '/api/network/vlans';
    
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
            hideVLANModal();
            updateVLANs();
            showNotification('VLAN erfolgreich gespeichert', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Speichern des VLANs');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Speichern des VLANs', 'error');
    });
}

// VLAN bearbeiten
function editVLAN(vlanId) {
    fetch(`/api/network/vlans/${vlanId}`)
        .then(response => response.json())
        .then(vlan => {
            showVLANModal(vlan);
        })
        .catch(error => {
            console.error('Fehler beim Laden des VLANs:', error);
            showNotification('Fehler beim Laden des VLANs', 'error');
        });
}

// VLAN löschen
function deleteVLAN(vlanId) {
    fetch(`/api/network/vlans/${vlanId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            updateVLANs();
            showNotification('VLAN erfolgreich gelöscht', 'success');
        } else {
            throw new Error(data.message || 'Fehler beim Löschen des VLANs');
        }
    })
    .catch(error => {
        console.error('Fehler:', error);
        showNotification(error.message || 'Fehler beim Löschen des VLANs', 'error');
    });
}
