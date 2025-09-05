// Initialisierung, wenn das DOM geladen ist
document.addEventListener('DOMContentLoaded', () => {
    // Erstellt die Icons
    lucide.createIcons();

    // Definiert die Navigationspunkte
    const navItems = [
        { id: 'dashboard', title: 'Übersicht', icon: 'layout-dashboard' },
        { id: 'geraete', title: 'Netzwerkgeräte', icon: 'hard-drive' },
        { id: 'bedrohungen', title: 'Bedrohungen', icon: 'shield' },
        { id: 'firewall', title: 'Firewall', icon: 'gantt-chart-square' },
        { id: 'logs', title: 'Logs', icon: 'file-text' },
    ];

    const bottomNavItems = [
        { id: 'einstellungen', title: 'Einstellungen', icon: 'settings' },
    ];

    const mainNav = document.getElementById('main-nav');
    const bottomNav = document.getElementById('bottom-nav');
    const pageContent = document.getElementById('page-content');
    const currentPageTitle = document.getElementById('current-page-title');

    // Funktion zum Laden und Anzeigen einer Seite
    async function loadPage(pageId) {
        try {
            // Aktiven Zustand in der Navigation setzen
            updateNavActiveState(pageId);
            // Titel der Seite aktualisieren
            const pageTitle = navItems.find(p => p.id === pageId)?.title || bottomNavItems.find(p => p.id === pageId)?.title || 'Page not found';
            currentPageTitle.textContent = pageTitle;

            // HTML-Inhalt für die Seite laden
            const response = await fetch(`pages/${pageId}.html`);
            if (!response.ok) {
                pageContent.innerHTML = `
                    <div class="flex items-center justify-center h-full">
                        <div class="text-center p-8 max-w-md">
                            <div class="text-red-500 text-6xl mb-4">
                                <i data-lucide="alert-triangle" class="h-16 w-16 mx-auto"></i>
                            </div>
                            <h2 class="text-2xl font-bold text-gray-100 mb-2">Seite nicht gefunden</h2>
                            <p class="text-gray-400 mb-6">Die angeforderte Seite konnte nicht geladen werden.</p>
                            <button onclick="loadPage('dashboard')" class="px-4 py-2 bg-teal-600 text-white rounded-md hover:bg-teal-700 transition-colors">
                                Zum Dashboard
                            </button>
                        </div>
                    </div>
                `;
                lucide.createIcons();
                return;
            }
            
            pageContent.innerHTML = await response.text();
            
            // Erstellt alle neuen Icons, die durch das Laden des Inhalts hinzugefügt wurden
            lucide.createIcons();

            // Seitenspezifisches JavaScript ausführen
            switch(pageId) {
                case 'dashboard':
                    initDashboardPage();
                    break;
                case 'geraete':
                    initGeraetePage();
                    break;
                case 'bedrohungen':
                    initBedrohungenPage();
                    break;
                case 'firewall':
                    initFirewallPage();
                    break;
                case 'logs':
                    initLogsPage();
                    break;
                case 'einstellungen':
                    initEinstellungenPage();
                    break;
            }

        } catch (error) {
            console.error(`Error loading page ${pageId}:`, error);
            pageContent.innerHTML = `
                <div class="flex items-center justify-center h-full">
                    <div class="text-center p-8 max-w-md">
                        <div class="text-red-500 text-6xl mb-4">
                            <i data-lucide="alert-circle" class="h-16 w-16 mx-auto"></i>
                        </div>
                        <h2 class="text-2xl font-bold text-gray-100 mb-2">Ein Fehler ist aufgetreten</h2>
                        <p class="text-gray-400 mb-6">Die Seite konnte nicht geladen werden. Bitte versuchen Sie es später erneut.</p>
                        <button onclick="loadPage('dashboard')" class="px-4 py-2 bg-teal-600 text-white rounded-md hover:bg-teal-700 transition-colors">
                            Zum Dashboard
                        </button>
                    </div>
                </div>
            `;
            lucide.createIcons();
        }
    }

    // Funktion zur Aktualisierung des aktiven Zustands in der Navigation
    function updateNavActiveState(activeId) {
        [...mainNav.children, ...bottomNav.children].forEach(link => {
            if (link.dataset.pageId === activeId) {
                link.classList.add('bg-teal-500/20', 'text-teal-300');
                link.classList.remove('hover:bg-gray-700/50', 'hover:text-gray-100');
            } else {
                link.classList.remove('bg-teal-500/20', 'text-teal-300');
                link.classList.add('hover:bg-gray-700/50', 'hover:text-gray-100');
            }
        });
    }

    // Baut die Navigationslinks
    function buildNav(container, items) {
        items.forEach(item => {
            const link = document.createElement('a');
            link.href = `#${item.id}`;
            link.dataset.pageId = item.id;
            link.className = 'flex items-center px-4 py-2.5 text-sm font-medium rounded-lg transition-colors duration-200';
            link.innerHTML = `
                <i data-lucide="${item.icon}" class="h-5 w-5 mr-3"></i>
                ${item.title}
            `;
            link.addEventListener('click', (e) => {
                e.preventDefault();
                loadPage(item.id);
            });
            container.appendChild(link);
        });
    }

    // Initialisiert die Navigation
    buildNav(mainNav, navItems);
    buildNav(bottomNav, bottomNavItems);

    // Lädt die initiale Seite (Dashboard)
    loadPage('dashboard');
});

// --- Globale Variablen ---
let devicesCache = [];
let lastDevicesUpdate = null;
let refreshInterval = null;
let lastUpdateTime = null;

// --- Seitenspezifische Initialisierungsfunktionen ---

// Basis-URL für die API
const API_BASE_URL = 'http://localhost:5000';

async function loadDevices() {
    const loadingElement = document.getElementById('devices-loading');
    const errorElement = document.getElementById('devices-error');
    const devicesContainer = document.getElementById('devices-container');
    
    if (!loadingElement || !errorElement || !devicesContainer) return;
    
    // Zeige Ladeindikator nur beim ersten Laden oder nach einem Fehler
    if (devicesCache.length === 0 || errorElement.style.display === 'block') {
        loadingElement.style.display = 'block';
    }
    
    errorElement.style.display = 'none';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/devices`, {
            method: 'GET',
            headers: {
                'Cache-Control': 'no-cache, no-store, must-revalidate',
                'Pragma': 'no-cache',
                'Expires': '0',
                'Content-Type': 'application/json'
            },
            mode: 'cors',
            credentials: 'same-origin'
        });
        
        if (!response.ok) throw new Error('Geräteliste konnte nicht geladen werden');
        
        const devices = await response.json();
        
        // Prüfe, ob sich die Geräteliste geändert hat
        const devicesChanged = JSON.stringify(devices) !== JSON.stringify(devicesCache);
        
        if (devicesChanged) {
            devicesCache = devices;
            lastDevicesUpdate = new Date();
            updateDevicesList(devices);
        }
        
        return devices;
        
    } catch (error) {
        console.error('Fehler beim Laden der Geräteliste:', error);
        
        // Zeige Fehler nur an, wenn noch keine Geräte geladen wurden
        if (devicesCache.length === 0) {
            errorElement.innerHTML = `
                <div class="text-center py-4">
                    <i data-lucide="alert-triangle" class="h-8 w-8 text-yellow-400 mx-auto mb-2"></i>
                    <p class="text-yellow-400 mb-2">Fehler beim Laden der Geräteliste</p>
                    <p class="text-sm text-gray-400 mb-3">${error.message || 'Stellen Sie sicher, dass das Backend auf Port 5000 läuft'}</p>
                    <button onclick="loadDevices()" class="text-blue-400 hover:text-blue-300 text-sm flex items-center mx-auto">
                        <i data-lucide="refresh-cw" class="h-4 w-4 mr-1"></i>
                        Erneut versuchen
                    </button>
                </div>
            `;
            lucide.createIcons();
            errorElement.style.display = 'block';
        } else {
            // Zeige eine Warnung an, dass die Daten möglicherweise veraltet sind
            showNotification('Geräteliste konnte nicht aktualisiert werden', 'warning');
        }
        
        throw error;
        
    } finally {
        loadingElement.style.display = 'none';
    }
}

// Hilfsfunktion zum Abrufen eines Geräts aus dem Cache
function getCachedDevice(ip) {
    return devicesCache.find(device => device.ip === ip);
}

/**
 * Updates the devices list in the UI
 * @param {Array} devices - Array of device objects to display
 */
function updateDevicesList(devices) {
    const devicesContainer = document.getElementById('devices-container');
    if (!devicesContainer) return;
    
    // Handle empty device list
    if (!devices || devices.length === 0) {
        devicesContainer.innerHTML = `
            <div class="text-center py-8 text-gray-500">
                <i data-lucide="wifi-off" class="h-10 w-10 mx-auto mb-3"></i>
                <p class="text-gray-400">Keine Geräte gefunden</p>
                <button onclick="loadAllData()" class="mt-3 text-blue-400 hover:text-blue-300 text-sm flex items-center mx-auto">
                    <i data-lucide="refresh-cw" class="h-4 w-4 mr-1"></i>
                    Erneut versuchen
                </button>
            </div>
        `;
        lucide.createIcons();
        return;
    }
    
    // Sort devices by online status and then by IP address
    const sortedDevices = [...devices].sort((a, b) => {
        // Online devices first
        if (a.status === 'online' && b.status !== 'online') return -1;
        if (a.status !== 'online' && b.status === 'online') return 1;
        
        // Then sort by IP address
        const ipA = a.ip.split('.').map(Number);
        const ipB = b.ip.split('.').map(Number);
        for (let i = 0; i < 4; i++) {
            if (ipA[i] !== ipB[i]) return ipA[i] - ipB[i];
        }
        return 0;
    });
    
    // Create a map of existing devices for efficient updates
    const existingDevices = new Map();
    Array.from(devicesContainer.children).forEach(child => {
        if (child.dataset.ip) {
            existingDevices.set(child.dataset.ip, child);
        }
    });
    
    // Create a document fragment for batch DOM updates
    const fragment = document.createDocumentFragment();
    
    // Process each device
    sortedDevices.forEach(device => {
        let deviceElement = existingDevices.get(device.ip);
        
        if (deviceElement) {
            // Update existing device element
            updateDeviceElement(deviceElement, device);
            existingDevices.delete(device.ip);
        } else {
            // Create new device element
            deviceElement = createDeviceElement(device);
        }
        
        if (deviceElement) {
            fragment.appendChild(deviceElement);
        }
    });
    
    // Remove devices that are no longer present
    existingDevices.forEach(element => {
        if (element.parentNode === devicesContainer) {
            devicesContainer.removeChild(element);
        }
    });
    
    // Clear container and add new/updated devices
    devicesContainer.innerHTML = '';
    devicesContainer.appendChild(fragment);
    
    // Update icons for new elements
    lucide.createIcons();
}

// Erstellt ein neues Geräte-Element
function createDeviceElement(device) {
    if (!device || !device.ip) return null;
    
    const deviceElement = document.createElement('div');
    deviceElement.className = 'p-4 hover:bg-gray-700/30 transition-colors cursor-pointer border-b border-gray-700/30';
    deviceElement.dataset.ip = device.ip;
    
    deviceElement.innerHTML = `
        <div class="flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="p-2 rounded-lg bg-gray-700/50">
                    <i data-lucide="${getDeviceIcon(device)}" class="h-5 w-5"></i>
                </div>
                <div class="min-w-0">
                    <p class="font-medium truncate">${device.hostname || 'Unbekannt'}</p>
                    <p class="text-xs text-gray-400 truncate">${device.ip} • ${device.mac || 'Keine MAC'}</p>
                </div>
            </div>
            <div class="text-right">
                <span class="inline-block w-2 h-2 rounded-full ${device.status === 'online' ? 'bg-green-500' : 'bg-gray-500'}"></span>
                <p class="text-xs text-gray-400 mt-1">${device.type || 'Unbekannt'}</p>
            </div>
        </div>
    `;
    
    // Event-Listener für Klick auf das Gerät
    deviceElement.addEventListener('click', () => {
        showDeviceDetails(device);
    });
    
    return deviceElement;
}

// Aktualisiert ein bestehendes Geräte-Element
function updateDeviceElement(element, device) {
    if (!element || !device) return;
    
    element.dataset.ip = device.ip;
    
    // Update nur die Teile, die sich geändert haben
    const statusDot = element.querySelector('.w-2.h-2');
    if (statusDot) {
        statusDot.className = `inline-block w-2 h-2 rounded-full ${device.status === 'online' ? 'bg-green-500' : 'bg-gray-500'}`;
    }
    
    const hostnameEl = element.querySelector('p.font-medium');
    if (hostnameEl) {
        hostnameEl.textContent = device.hostname || 'Unbekannt';
    }
    
    const ipEl = element.querySelector('p.text-xs.text-gray-400');
    if (ipEl) {
        ipEl.textContent = `${device.ip} • ${device.mac || 'Keine MAC'}`;
    }
    
    const typeEl = element.querySelector('p.text-xs.text-gray-400.mt-1');
    if (typeEl) {
        typeEl.textContent = device.type || 'Unbekannt';
    }
    
    const iconEl = element.querySelector('i[data-lucide]');
    if (iconEl) {
        const newIcon = getDeviceIcon(device);
        if (iconEl.dataset.lucide !== newIcon) {
            iconEl.dataset.lucide = newIcon;
            lucide.createIcons();
        }
    }
}

// Hilfsfunktion zum Bestimmen des passenden Icons für ein Gerät
function getDeviceIcon(device) {
    const type = (device.type || '').toLowerCase();
    
    if (type.includes('apple')) return 'apple';
    if (type.includes('windows')) return 'monitor';
    if (type.includes('android') || type.includes('smartphone')) return 'smartphone';
    if (type.includes('tablet')) return 'tablet';
    if (type.includes('router') || type.includes('switch')) return 'router';
    if (type.includes('printer') || type.includes('drucker')) return 'printer';
    if (type.includes('raspberry')) return 'raspberry';
    if (type.includes('server')) return 'server';
    
    return 'hard-drive';
}

// Globale Variablen für die Charts
let trafficChart = null;
let devicesChart = null;

// Formatierung der letzten Aktivität
function formatLastSeen(dateStr) {
    if (!dateStr) return 'Nie online';
    
    const date = new Date(dateStr);
    if (isNaN(date.getTime())) return 'Ungültiges Datum';
    
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);
    
    if (diffInSeconds < 60) return 'Gerade eben';
    if (diffInSeconds < 3600) return `Vor ${Math.floor(diffInSeconds / 60)} Min`;
    if (diffInSeconds < 86400) return `Heute, ${date.toLocaleTimeString('de-DE', {hour: '2-digit', minute:'2-digit'})}`;
    
    return date.toLocaleDateString('de-DE', {day: '2-digit', month: '2-digit', hour: '2-digit', minute:'2-digit'});
}

// Zeigt die Details eines Geräts an
async function showDeviceDetails(device) {
    const detailsContainer = document.getElementById('device-details');
    if (!detailsContainer) return;

    try {
        // Show loading state
        detailsContainer.innerHTML = `
            <div class="text-center py-8">
                <i data-lucide="loader-2" class="h-8 w-8 mx-auto mb-2 animate-spin"></i>
                <p>Lade Gerätedetails...</p>
            </div>
        `;
        lucide.createIcons();

        // In a real app, we would fetch device details from an API
        // const response = await fetch(`/api/devices/${device.ip}`);
        // const deviceDetails = await response.json();
        
        // For now, use the device object directly
        const deviceDetails = device;

        // Update the UI with device details
        detailsContainer.innerHTML = `
            <div class="space-y-4">
                <div class="flex items-center space-x-3 mb-4">
                    <div class="p-3 rounded-xl bg-blue-500/10">
                        <i data-lucide="${getDeviceIcon(deviceDetails)}" class="h-6 w-6"></i>
                    </div>
                    <div>
                        <h3 class="text-lg font-semibold">${deviceDetails.hostname || 'Unbekannt'}</h3>
                        <p class="text-sm text-gray-400">${deviceDetails.ip || 'Keine IP'}</p>
                    </div>
                </div>
                
                <div class="space-y-3">
                    <div class="flex justify-between">
                        <span class="text-gray-400">Status</span>
                        <span class="flex items-center">
                            <span class="inline-block w-2 h-2 rounded-full ${deviceDetails.status === 'online' ? 'bg-green-500' : 'bg-gray-500'} mr-2"></span>
                            ${deviceDetails.status === 'online' ? 'Online' : 'Offline'}
                        </span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-400">MAC-Adresse</span>
                        <span class="font-mono">${deviceDetails.mac || 'Unbekannt'}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-400">Gerätetyp</span>
                        <span>${deviceDetails.type || 'Unbekannt'}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-400">Letzte Aktivität</span>
                        <span>${formatLastSeen(deviceDetails.last_seen)}</span>
                    </div>
                    <div class="pt-3 mt-3 border-t border-gray-700">
                        <div class="flex justify-between mb-1">
                            <span class="text-gray-400">Download</span>
                            <span class="font-mono">${(deviceDetails.traffic?.download || 0).toLocaleString()} KB/s</span>
                        </div>
                        <div class="w-full bg-gray-700 rounded-full h-2 mb-3">
                            <div class="bg-blue-500 h-2 rounded-full" style="width: ${Math.min(100, (deviceDetails.traffic?.download || 0) / 10)}%"></div>
                        </div>
                        <div class="flex justify-between mb-1">
                            <span class="text-gray-400">Upload</span>
                            <span class="font-mono">${(deviceDetails.traffic?.upload || 0).toLocaleString()} KB/s</span>
                        </div>
                        <div class="w-full bg-gray-700 rounded-full h-2">
                            <div class="bg-green-500 h-2 rounded-full" style="width: ${Math.min(100, (deviceDetails.traffic?.upload || 0) / 5)}%"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Update icons
        lucide.createIcons();
        
    } catch (error) {
        console.error('Fehler beim Laden der Gerätedetails:', error);
        detailsContainer.innerHTML = `
            <div class="text-center text-red-400">
                <i data-lucide="alert-circle" class="h-8 w-8 mx-auto mb-2"></i>
                <p>Fehler beim Laden der Gerätedetails</p>
                <p class="text-sm text-gray-400 mt-1">${error.message || 'Unbekannter Fehler'}</p>
            </div>
        `;
        lucide.createIcons();
    }
}

// Globale Variable für das Aktualisierungs-Intervall

async function initDashboardPage() {
    // Event-Listener für den Aktualisieren-Button
    const refreshBtn = document.getElementById('refresh-devices');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', async () => {
            // Button deaktivieren während des Ladens
            refreshBtn.disabled = true;
            refreshBtn.innerHTML = '<i data-lucide="loader-2" class="h-4 w-4 animate-spin"></i> Wird aktualisiert...';
            lucide.createIcons();
            
            try {
                await loadAllData();
                
                // Erfolgsmeldung anzeigen
                const originalHtml = refreshBtn.innerHTML;
                refreshBtn.innerHTML = '<i data-lucide="check" class="h-4 w-4"></i> Aktualisiert';
                lucide.createIcons();
                
                // Nach 2 Sekunden zurücksetzen
                setTimeout(() => {
                    refreshBtn.innerHTML = originalHtml;
                    refreshBtn.disabled = false;
                }, 2000);
                
            } catch (error) {
                console.error('Fehler beim Aktualisieren:', error);
                refreshBtn.innerHTML = '<i data-lucide="alert-circle" class="h-4 w-4"></i> Fehler';
                lucide.createIcons();
                
                // Nach 2 Sekunden zurücksetzen
                setTimeout(() => {
                    refreshBtn.innerHTML = '<i data-lucide="refresh-cw" class="h-4 w-4"></i> Aktualisieren';
                    refreshBtn.disabled = false;
                    lucide.createIcons();
                }, 2000);
            }
        });
    }
    
    // Event-Listener für den Scan-Button
    const scanBtn = document.getElementById('start-scan');
    if (scanBtn) {
        scanBtn.addEventListener('click', async () => {
            // Button deaktivieren während des Scans
            scanBtn.disabled = true;
            scanBtn.innerHTML = '<i data-lucide="loader-2" class="h-4 w-4 animate-spin"></i> Scannt...';
            lucide.createIcons();
            
            try {
                const response = await fetch('/api/scan', { method: 'POST' });
                if (!response.ok) throw new Error('Scan fehlgeschlagen');
                
                // Erfolgsmeldung anzeigen
                scanBtn.innerHTML = '<i data-lucide="check" class="h-4 w-4"></i> Gescannt';
                
                // Nach 2 Sekunden die Geräteliste aktualisieren
                setTimeout(async () => {
                    await loadAllData();
                    scanBtn.innerHTML = '<i data-lucide="refresh-cw" class="h-4 w-4"></i> Neu scannen';
                    scanBtn.disabled = false;
                    lucide.createIcons();
                }, 2000);
                
            } catch (error) {
                console.error('Fehler beim Scannen:', error);
                scanBtn.innerHTML = '<i data-lucide="x" class="h-4 w-4"></i> Fehler';
                
                // Nach 2 Sekunden zurücksetzen
                setTimeout(() => {
                    scanBtn.innerHTML = '<i data-lucide="refresh-cw" class="h-4 w-4"></i> Neu scannen';
                    scanBtn.disabled = false;
                    lucide.createIcons();
                }, 2000);
            }
        });
    }
    
    // Initialer Ladevorgang
    await loadAllData();
    
    // Bestehendes Intervall löschen, falls vorhanden
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
    
    // Neues Intervall für die regelmäßige Aktualisierung (alle 30 Sekunden)
    refreshInterval = setInterval(loadAllData, 30000);
    
    // Icons aktualisieren
    lucide.createIcons();
    
    // Initialize Top Devices Chart
    const topDevicesCtx = document.getElementById('top-devices-chart')?.getContext('2d');
    if (topDevicesCtx) {
        new Chart(topDevicesCtx, {
            type: 'bar',
            data: {
                labels: ['Hauptserver', 'Arbeitsplatz-01', 'Datenbank', 'Backup-Server', 'Drucker'],
                datasets: [{
                    label: 'Traffic (MB)',
                    data: [1245, 890, 670, 450, 120],
                    backgroundColor: '#3B82F6',
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: { enabled: true }
                },
                scales: {
                    x: { 
                        grid: { display: false },
                        ticks: { color: '#9CA3AF' }
                    },
                    y: { 
                        beginAtZero: true,
                        grid: { color: '#374151' },
                        ticks: { color: '#9CA3AF' }
                    }
                }
            }
        });
    }
}

async function loadAllData() {
    const loadingStartTime = Date.now();
    
    try {
        // Lade-Status anzeigen
        updateLoadingState(true);
        
        // Führe alle Ladevorgänge parallel aus
        const [devices, traffic, stats] = await Promise.all([
            loadDevices(),
            loadTrafficData(),
            loadNetworkStats()
        ]);
        
        // Aktualisiere die letzte Aktualisierungszeit
        lastUpdateTime = new Date();
        updateLastUpdatedTime();
        
        // Prüfe auf veraltete Daten
        const loadingDuration = Date.now() - loadingStartTime;
        if (loadingDuration > 10000) { // Wenn das Laden länger als 10 Sekunden gedauert hat
            console.warn('Ladevorgang dauerte länger als erwartet:', loadingDuration, 'ms');
        }
        
        return { devices, traffic, stats };
        
    } catch (error) {
        console.error('Fehler beim Laden der Daten:', error);
        showNotification('Fehler beim Laden der Daten', 'error');
        throw error; // Weiterwerfen, damit Aufrufer den Fehler behandeln kann
    } finally {
        updateLoadingState(false);
    }
}

function updateLoadingState(isLoading) {
    const loadingElements = document.querySelectorAll('.loading-indicator');
    const refreshButton = document.getElementById('refresh-devices');
    
    if (isLoading) {
        // Zeige Ladeindikatoren an
        loadingElements.forEach(el => el.classList.remove('hidden'));
        if (refreshButton) {
            refreshButton.disabled = true;
            refreshButton.innerHTML = '<i data-lucide="loader-2" class="h-4 w-4 animate-spin"></i> Wird geladen...';
            lucide.createIcons();
        }
    } else {
        // Verstecke Ladeindikatoren
        loadingElements.forEach(el => el.classList.add('hidden'));
        if (refreshButton) {
            refreshButton.disabled = false;
            refreshButton.innerHTML = '<i data-lucide="refresh-cw" class="h-4 w-4"></i> Aktualisieren';
            lucide.createIcons();
        }
    }
}

function updateLastUpdatedTime() {
    const timeElements = document.querySelectorAll('.last-updated-time');
    if (!timeElements.length || !lastUpdateTime) return;
    
    const formattedTime = lastUpdateTime.toLocaleTimeString('de-DE', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    
    timeElements.forEach(el => {
        el.textContent = `Zuletzt aktualisiert: ${formattedTime}`;
    });
}

// Hilfsfunktion für Benachrichtigungen
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed bottom-4 right-4 p-4 rounded-lg shadow-lg ${
        type === 'error' ? 'bg-red-500' : 
        type === 'success' ? 'bg-green-500' : 'bg-blue-500'
    } text-white flex items-center`;
    
    let icon = 'info';
    if (type === 'error') icon = 'alert-circle';
    if (type === 'success') icon = 'check-circle';
    
    notification.innerHTML = `
        <i data-lucide="${icon}" class="h-5 w-5 mr-2"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    lucide.createIcons();
    
    // Automatisch nach 5 Sekunden ausblenden
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.5s';
        
        setTimeout(() => {
            if (notification.parentNode) {
                document.body.removeChild(notification);
            }
        }, 500);
    }, 5000);
}

// Variable für die letzte Aktualisierung

async function loadNetworkStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/stats`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            },
            mode: 'cors',
            credentials: 'same-origin'
        });
        
        if (!response.ok) throw new Error('Netzwerkstatistiken konnten nicht geladen werden');
        
        const stats = await response.json();
        
        // Aktualisiere die Statistik-Karten
        document.getElementById('total-devices').textContent = stats.total_devices;
        document.getElementById('online-devices').textContent = stats.online_devices;
        document.getElementById('total-traffic').textContent = stats.total_traffic.toFixed(2) + ' MB';
        document.getElementById('threats-blocked').textContent = stats.threats_blocked;
        document.getElementById('bandwidth-usage').textContent = stats.bandwidth_usage.toFixed(2) + ' MB/s';
        
    } catch (error) {
        console.error('Fehler beim Laden der Netzwerkstatistiken:', error);
        // Setze Standardwerte, falls die Abfrage fehlschlägt
        document.getElementById('total-devices').textContent = '0';
        document.getElementById('online-devices').textContent = '0';
        document.getElementById('total-traffic').textContent = '0 MB';
        document.getElementById('threats-blocked').textContent = '0';
        document.getElementById('bandwidth-usage').textContent = '0 MB/s';
    }
}

async function loadTrafficData() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/traffic`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            },
            mode: 'cors',
            credentials: 'same-origin'
        });
        
        if (!response.ok) throw new Error('Traffic-Daten konnten nicht geladen werden');
        
        const trafficData = await response.json();
        updateTrafficChart(trafficData);
        
    } catch (error) {
        console.error('Fehler beim Laden der Traffic-Daten:', error);
    }
}

function updateTrafficChart(data) {
    const ctx = document.getElementById('traffic-chart')?.getContext('2d');
    if (!ctx) return;
    
    if (trafficChart) {
        // Aktualisiere bestehendes Diagramm
        trafficChart.data.labels = data.timestamps;
        trafficChart.data.datasets[0].data = data.download;
        trafficChart.data.datasets[1].data = data.upload;
        trafficChart.update();
    } else {
        // Erstelle neues Diagramm
        trafficChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.timestamps,
                datasets: [
                    {
                        label: 'Download (KB/s)',
                        data: data.download,
                        borderColor: '#4CAF50',
                        backgroundColor: 'rgba(76, 175, 80, 0.1)',
                        tension: 0.3,
                        fill: true
                    },
                    {
                        label: 'Upload (KB/s)',
                        data: data.upload,
                        borderColor: '#2196F3',
                        backgroundColor: 'rgba(33, 150, 243, 0.1)',
                        tension: 0.3,
                        fill: true
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Netzwerk-Traffic in Echtzeit'
                    },
                    legend: {
                        position: 'top',
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Geschwindigkeit (KB/s)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Zeit'
                        }
                    }
                }
            }
        });
    }
}
    
// Initialize live traffic chart
function initLiveTrafficChart() {
    const trafficCtx = document.getElementById('live-traffic-chart')?.getContext('2d');
    if (!trafficCtx) return null;
    
    const liveTrafficData = {
        labels: ['1m', '45s', '30s', '15s', 'Now'],
        datasets: [
            {
                label: 'Download',
                data: [88, 95, 110, 98, 125],
                borderColor: '#34D399',
                backgroundColor: 'rgba(52, 211, 153, 0.1)',
                fill: true,
                tension: 0.4,
            },
            {
                label: 'Upload',
                data: [45, 55, 60, 52, 75],
                borderColor: '#F87171',
                backgroundColor: 'rgba(248, 113, 113, 0.1)',
                fill: true,
                tension: 0.4,
            }
        ]
    };

    new Chart(trafficCtx, {
        type: 'line',
        data: liveTrafficData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#9CA3AF' } } },
            scales: {
                x: { ticks: { color: '#9CA3AF' }, grid: { color: '#374151' } },
                y: { ticks: { color: '#9CA3AF' }, grid: { color: '#374151' } }
            }
        }
    });
}

    // Top Devices Chart initialization moved to initDashboardPage function

function initGeraetePage() {
    // Gerätetabelle initialisieren
    const devices = [
        { name: 'Hauptserver', ip: '192.168.1.1', mac: '00:1A:2B:3C:4D:5E', type: 'Server', status: 'Online', lastSeen: 'Vor 2 Minuten' },
        { name: 'Arbeitsplatz-01', ip: '192.168.1.2', mac: '00:1A:2B:3C:4D:5F', type: 'PC', status: 'Online', lastSeen: 'Vor 5 Minuten' },
        { name: 'Datenbank', ip: '192.168.1.5', mac: '00:1A:2B:3C:4D:60', type: 'Server', status: 'Online', lastSeen: 'Vor 1 Minute' },
        { name: 'Drucker', ip: '192.168.1.10', mac: '00:1A:2B:3C:4D:61', type: 'Drucker', status: 'Offline', lastSeen: 'Vor 2 Tagen' },
        { name: 'Smartphone-Admin', ip: '192.168.1.15', mac: '00:1A:2B:3C:4D:62', type: 'Mobilgerät', status: 'Online', lastSeen: 'Vor 30 Sekunden' },
    ];

    const tableBody = document.getElementById('devices-table-body');
    if (tableBody) {
        tableBody.innerHTML = devices.map(device => `
            <tr class="border-t border-gray-700/50 hover:bg-gray-700/20">
                <td class="p-4 font-medium">${device.name}</td>
                <td class="p-4 font-mono text-sm">${device.ip}</td>
                <td class="p-4 font-mono text-sm text-gray-400">${device.mac}</td>
                <td class="p-4">
                    <span class="px-2 py-1 text-xs rounded-full bg-gray-700 text-gray-300">
                        ${device.type}
                    </span>
                </td>
                <td class="p-4">
                    <span class="flex items-center">
                        <span class="h-2 w-2 rounded-full ${device.status === 'Online' ? 'bg-green-500' : 'bg-gray-500'} mr-2"></span>
                        ${device.status}
                    </span>
                </td>
                <td class="p-4 text-sm text-gray-400">${device.lastSeen}</td>
                <td class="p-4">
                    <button class="text-gray-400 hover:text-white p-1 rounded-full hover:bg-gray-700">
                        <i data-lucide="more-vertical" class="h-4 w-4"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }
}

function initBedrohungenPage() {
    // 1. Threat Map
    const mapElement = document.getElementById('threat-map');
    if (mapElement) {
        const map = L.map(mapElement).setView([20, 0], 2);
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: ''
        }).addTo(map);
        
        // Beispiel-Marker für Angriffe
        L.circleMarker([51.5, -0.09], { radius: 8, color: '#EF4444', fillOpacity: 0.7 }).addTo(map).bindPopup('DDOS from London');
        L.circleMarker([40.71, -74.00], { radius: 6, color: '#F59E0B', fillOpacity: 0.7 }).addTo(map).bindPopup('Brute Force from NYC');
        L.circleMarker([52.52, 13.40], { radius: 10, color: '#EF4444', fillOpacity: 0.7 }).addTo(map).bindPopup('Malware from Berlin');
        L.circleMarker([37.77, -122.41], { radius: 7, color: '#F59E0B', fillOpacity: 0.7 }).addTo(map).bindPopup('Port Scan from San Francisco');
    }

    // 2. Pie Chart
    const pieCtx = document.getElementById('threat-pie-chart')?.getContext('2d');
    if (pieCtx) {
        const threatDistribution = {
            labels: ['Portscan', 'DDOS', 'Malware', 'Brute Force', 'SQL Injection'],
            datasets: [{
                data: [12, 9, 5, 8, 3],
                backgroundColor: ['#3B82F6', '#EF4444', '#E11D48', '#F59E0B', '#8B5CF6'],
                borderWidth: 0
            }]
        };
        new Chart(pieCtx, {
            type: 'doughnut',
            data: threatDistribution,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { 
                    legend: { 
                        position: 'bottom', 
                        labels: { 
                            color: '#9CA3AF',
                            padding: 20,
                            font: { size: 12 }
                        }
                    }
                },
                cutout: '70%',
                radius: '90%'
            }
        });
    }

    // 3. Threats Table
    const tableBody = document.getElementById('threats-table-body');
    if (tableBody) {
        const threats = [
            { created_date: new Date().toISOString(), source: '212.45.67.198', type: 'DDOS', risk_level: 'High', action_taken: 'Blocked' },
            { created_date: new Date(Date.now() - 3600000).toISOString(), source: '103.12.99.43', type: 'Portscan', risk_level: 'Medium', action_taken: 'Logged' },
            { created_date: new Date(Date.now() - 7200000).toISOString(), source: 'Server_Internal', type: 'Malware', risk_level: 'High', action_taken: 'Quarantined' },
            { created_date: new Date(Date.now() - 10800000).toISOString(), source: '185.143.223.1', type: 'Brute Force', risk_level: 'High', action_taken: 'Blocked' },
            { created_date: new Date(Date.now() - 14400000).toISOString(), source: '91.234.100.22', type: 'SQL Injection', risk_level: 'Critical', action_taken: 'Blocked' },
        ];
        
        const riskColors = {
            Low: 'bg-blue-500/20 text-blue-300 border-blue-500/30',
            Medium: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
            High: 'bg-orange-500/20 text-orange-300 border-orange-500/30',
            Critical: 'bg-red-500/20 text-red-300 border-red-500/30',
        };
        
        tableBody.innerHTML = threats.map(threat => `
            <tr class="border-t border-gray-700/50 hover:bg-gray-700/20">
                <td class="p-4 text-gray-400 text-sm">${new Date(threat.created_date).toLocaleString('de-DE')}</td>
                <td class="p-4 font-mono text-sm">${threat.source}</td>
                <td class="p-4 text-sm">${threat.type}</td>
                <td class="p-4">
                    <span class="px-2 py-1 text-xs font-medium rounded-md border ${riskColors[threat.risk_level] || 'bg-gray-500/20 text-gray-300 border-gray-500/30'}">
                        ${threat.risk_level}
                    </span>
                </td>
                <td class="p-4">
                    <span class="px-2 py-1 text-xs font-medium rounded-md border border-gray-600 text-gray-300">
                        ${threat.action_taken}
                    </span>
                </td>
            </tr>
        `).join('');
    }
}

function initFirewallPage() {
    // Firewall-Regeln für die Tabelle
    const firewallRules = [
        { name: 'HTTP Zugriff', protocol: 'TCP', source: 'Any', destination: '192.168.1.1', port: '80', action: 'Allow', interface: 'eth0' },
        { name: 'HTTPS Zugriff', protocol: 'TCP', source: 'Any', destination: '192.168.1.1', port: '443', action: 'Allow', interface: 'eth0' },
        { name: 'SSH Zugriff', protocol: 'TCP', source: '192.168.1.0/24', destination: '192.168.1.1', port: '22', action: 'Allow', interface: 'eth0' },
        { name: 'Ping', protocol: 'ICMP', source: 'Any', destination: '192.168.1.1', port: 'N/A', action: 'Allow', interface: 'eth0' },
        { name: 'Standard-Verweigerung', protocol: 'Any', source: 'Any', destination: 'Any', port: 'Any', action: 'Deny', interface: 'All' },
    ];

    const tableBody = document.getElementById('firewall-rules-body');
    if (tableBody) {
        tableBody.innerHTML = firewallRules.map(rule => `
            <tr class="border-t border-gray-700/50 hover:bg-gray-700/20">
                <td class="p-4 font-medium">${rule.name}</td>
                <td class="p-4 text-sm">${rule.protocol}</td>
                <td class="p-4 font-mono text-sm">${rule.source}</td>
                <td class="p-4 font-mono text-sm">${rule.destination}</td>
                <td class="p-4 text-sm">${rule.port}</td>
                <td class="p-4">
                    <span class="px-2 py-1 text-xs font-medium rounded-md ${rule.action === 'Allow' ? 'bg-green-500/20 text-green-300 border border-green-500/30' : 'bg-red-500/20 text-red-300 border border-red-500/30'}">
                        ${rule.action}
                    </span>
                </td>
                <td class="p-4 text-sm">${rule.interface}</td>
                <td class="p-4">
                    <div class="flex items-center space-x-2">
                        <button class="text-gray-400 hover:text-blue-400 p-1 rounded-full hover:bg-gray-700">
                            <i data-lucide="edit-2" class="h-4 w-4"></i>
                        </button>
                        <button class="text-gray-400 hover:text-red-400 p-1 rounded-full hover:bg-gray-700">
                            <i data-lucide="trash-2" class="h-4 w-4"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join('');
    }
    
    // Firewall-Status Toggle Event
    const firewallToggle = document.getElementById('firewall-toggle');
    if (firewallToggle) {
        firewallToggle.addEventListener('change', function() {
            const statusText = document.getElementById('firewall-status-text');
            if (this.checked) {
                statusText.textContent = 'Aktiv';
                statusText.className = 'text-green-400';
            } else {
                statusText.textContent = 'Inaktiv';
                statusText.className = 'text-red-400';
            }
        });
    }
}

function initLogsPage() {
    // Log-Einträge für die Tabelle
    const logEntries = [
        { time: new Date().toISOString(), type: 'ERROR', source: 'kernel', message: 'CPU0: Core temperature above threshold', details: 'CPU 0: Package temperature above threshold, cpu clock throttled' },
        { time: new Date(Date.now() - 3600000).toISOString(), type: 'WARNING', source: 'httpd', message: 'Server reached MaxRequestWorkers' },
        { time: new Date(Date.now() - 7200000).toISOString(), type: 'INFO', source: 'systemd', message: 'Started Daily apt upgrade and clean activities' },
        { time: new Date(Date.now() - 10800000).toISOString(), type: 'CRITICAL', source: 'fail2ban', message: 'Ban 185.143.223.1' },
    ];
    
    const logLevels = {
        'INFO': 'text-blue-400',
        'WARNING': 'text-yellow-400',
        'ERROR': 'text-orange-400',
        'CRITICAL': 'text-red-400'
    };
    
    const logTableBody = document.getElementById('logs-table-body');
    if (logTableBody) {
        logTableBody.innerHTML = logEntries.map(entry => {
            const logTime = new Date(entry.time);
            const formattedTime = logTime.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
            const formattedDate = logTime.toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit', year: 'numeric' });
            
            return `
                <tr class="border-t border-gray-700/50 hover:bg-gray-700/20">
                    <td class="p-4 text-gray-400 text-sm">${formattedTime}<br><span class="text-gray-500 text-xs">${formattedDate}</span></td>
                    <td class="p-4">
                        <span class="px-2 py-1 text-xs font-medium rounded-md ${logLevels[entry.type] || 'text-gray-400'} bg-gray-700/50">
                            ${entry.type}
                        </span>
                    </td>
                    <td class="p-4 text-sm text-gray-300">${entry.source}</td>
                    <td class="p-4 text-sm">${entry.message}</td>
                    <td class="p-4">
                        <button class="text-gray-400 hover:text-white p-1 rounded-full hover:bg-gray-700">
                            <i data-lucide="more-vertical" class="h-4 w-4"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }
    
    // Log-Filter Event-Listener
    const logFilter = document.getElementById('log-filter');
    if (logFilter) {
        logFilter.addEventListener('change', function() {
            console.log('Filter changed to:', this.value);
            // Hier würde die Logik zum Filtern der Log-Einträge stehen
        });
    }
}

function initEinstellungenPage() {
    // Einstellungen Tabs initialisieren
    const settingsTabs = document.querySelectorAll('.settings-tab');
    const settingsContents = document.querySelectorAll('.settings-content');
    
    settingsTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.getAttribute('data-tab');
            
            // Aktiven Tab aktualisieren
            settingsTabs.forEach(t => {
                t.classList.remove('bg-teal-500/20', 'text-teal-300');
                t.classList.add('hover:bg-gray-800/50', 'text-gray-300');
            });
            tab.classList.remove('hover:bg-gray-800/50', 'text-gray-300');
            tab.classList.add('bg-teal-500/20', 'text-teal-300');
            
            // Zielinhalt anzeigen
            settingsContents.forEach(content => {
                content.classList.add('hidden');
            });
            document.getElementById(`${target}-settings`).classList.remove('hidden');
        });
    });
    
    // Passwort-Ändern-Formular
    const changePasswordForm = document.getElementById('change-password-form');
    if (changePasswordForm) {
        changePasswordForm.addEventListener('submit', function(e) {
            e.preventDefault();
            // Hier würde die Logik zum Ändern des Passworts stehen
            alert('Passwort wurde erfolgreich geändert!');
        });
    }
    
    // Theme-Umschalter
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('change', function() {
            if (this.checked) {
                document.documentElement.classList.add('dark');
                localStorage.setItem('theme', 'dark');
            } else {
                document.documentElement.classList.remove('dark');
                localStorage.setItem('theme', 'light');
            }
        });
        
        // Theme beim Laden überprüfen
        if (localStorage.getItem('theme') === 'dark' || (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
            themeToggle.checked = true;
            document.documentElement.classList.add('dark');
        } else {
            themeToggle.checked = false;
            document.documentElement.classList.remove('dark');
        }
    }
}
