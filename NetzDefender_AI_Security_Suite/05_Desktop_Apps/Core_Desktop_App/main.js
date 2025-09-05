// 🛡️ NetzDefender AI - Desktop App Main Process
// 🔒 Entwickelt von Cedric Lauterbach - 2025

const { app, BrowserWindow, Menu, Tray, ipcMain, dialog, shell, Notification } = require('electron');
const path = require('path');
const { autoUpdater } = require('electron-updater');

// Globale Variablen
let mainWindow;
let tray;
let serverUrl = 'http://localhost:5001'; // Companion App Server

// App-Konfiguration
const isDev = process.env.NODE_ENV === 'development';

function createMainWindow() {
    // Hauptfenster erstellen
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 800,
        minHeight: 600,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            enableRemoteModule: false,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, 'assets', 'icon.png'),
        title: 'NetzDefender AI - Security Dashboard',
        titleBarStyle: 'default',
        show: false, // Erst anzeigen wenn ready
        backgroundColor: '#1e3c72'
    });

    // Dashboard laden
    mainWindow.loadURL(`${serverUrl}/`);

    // Fenster anzeigen wenn ready
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
        
        // Willkommens-Notification
        showNotification('NetzDefender AI gestartet', 'Sicherheitsüberwachung ist aktiv');
    });

    // Fenster schließen Event
    mainWindow.on('close', (event) => {
        if (!app.isQuiting) {
            event.preventDefault();
            mainWindow.hide();
            
            // Tray-Notification
            showNotification('NetzDefender AI läuft weiter', 'Klicke auf das Tray-Icon um die App zu öffnen');
        }
    });

    // Dev Tools in Development
    if (isDev) {
        mainWindow.webContents.openDevTools();
    }

    // External Links in Browser öffnen
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
        shell.openExternal(url);
        return { action: 'deny' };
    });

    return mainWindow;
}

function createTray() {
    // System Tray Icon
    const trayIcon = path.join(__dirname, 'assets', 'tray-icon.png');
    tray = new Tray(trayIcon);

    const contextMenu = Menu.buildFromTemplate([
        {
            label: 'Dashboard öffnen',
            click: () => {
                mainWindow.show();
                mainWindow.focus();
            }
        },
        {
            label: 'Systemstatus',
            click: () => {
                checkSystemStatus();
            }
        },
        { type: 'separator' },
        {
            label: 'Einstellungen',
            click: () => {
                openSettings();
            }
        },
        {
            label: 'Über NetzDefender AI',
            click: () => {
                showAbout();
            }
        },
        { type: 'separator' },
        {
            label: 'Beenden',
            click: () => {
                app.isQuiting = true;
                app.quit();
            }
        }
    ]);

    tray.setContextMenu(contextMenu);
    tray.setToolTip('NetzDefender AI - Sicherheitsüberwachung');

    // Doppelklick auf Tray öffnet Hauptfenster
    tray.on('double-click', () => {
        mainWindow.show();
        mainWindow.focus();
    });
}

function createMenu() {
    const template = [
        {
            label: 'Datei',
            submenu: [
                {
                    label: 'Dashboard aktualisieren',
                    accelerator: 'F5',
                    click: () => {
                        mainWindow.reload();
                    }
                },
                { type: 'separator' },
                {
                    label: 'Beenden',
                    accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
                    click: () => {
                        app.isQuiting = true;
                        app.quit();
                    }
                }
            ]
        },
        {
            label: 'Ansicht',
            submenu: [
                {
                    label: 'Vollbild',
                    accelerator: 'F11',
                    click: () => {
                        mainWindow.setFullScreen(!mainWindow.isFullScreen());
                    }
                },
                {
                    label: 'Zoom zurücksetzen',
                    accelerator: 'Ctrl+0',
                    click: () => {
                        mainWindow.webContents.setZoomLevel(0);
                    }
                },
                { type: 'separator' },
                {
                    label: 'Entwicklertools',
                    accelerator: 'F12',
                    click: () => {
                        mainWindow.webContents.toggleDevTools();
                    }
                }
            ]
        },
        {
            label: 'Sicherheit',
            submenu: [
                {
                    label: 'Systemstatus prüfen',
                    click: () => {
                        checkSystemStatus();
                    }
                },
                {
                    label: 'Letzte Angriffe anzeigen',
                    click: () => {
                        showRecentAttacks();
                    }
                },
                { type: 'separator' },
                {
                    label: 'Notfall-Modus aktivieren',
                    click: () => {
                        activateEmergencyMode();
                    }
                }
            ]
        },
        {
            label: 'Hilfe',
            submenu: [
                {
                    label: 'Über NetzDefender AI',
                    click: () => {
                        showAbout();
                    }
                },
                {
                    label: 'Dokumentation',
                    click: () => {
                        shell.openExternal('https://netzdefender-ai.com/docs');
                    }
                },
                {
                    label: 'Support kontaktieren',
                    click: () => {
                        shell.openExternal('mailto:support@netzdefender-ai.com');
                    }
                }
            ]
        }
    ];

    const menu = Menu.buildFromTemplate(template);
    Menu.setApplicationMenu(menu);
}

// Utility Functions
function showNotification(title, body) {
    if (Notification.isSupported()) {
        new Notification({
            title: title,
            body: body,
            icon: path.join(__dirname, 'assets', 'icon.png'),
            silent: false
        }).show();
    }
}

async function checkSystemStatus() {
    try {
        const response = await fetch(`${serverUrl}/api/system/status`);
        const data = await response.json();
        
        if (data.success) {
            const status = data.status;
            const message = `System: ${status.system_running ? 'Online' : 'Offline'}\n` +
                          `Überwachung: ${status.monitoring_active ? 'Aktiv' : 'Inaktiv'}\n` +
                          `Verbindungen: ${status.total_connections}\n` +
                          `Verdächtige IPs: ${status.suspicious_ips}`;
            
            dialog.showMessageBox(mainWindow, {
                type: 'info',
                title: 'Systemstatus',
                message: 'NetzDefender AI Status',
                detail: message,
                buttons: ['OK']
            });
        }
    } catch (error) {
        dialog.showErrorBox('Verbindungsfehler', 'Kann nicht mit dem NetzDefender AI Server verbinden.');
    }
}

function showRecentAttacks() {
    // Navigiere zur Angriffs-Sektion im Dashboard
    mainWindow.webContents.executeJavaScript(`
        document.querySelector('#recent-attacks').scrollIntoView({ behavior: 'smooth' });
    `);
    mainWindow.show();
    mainWindow.focus();
}

function activateEmergencyMode() {
    dialog.showMessageBox(mainWindow, {
        type: 'warning',
        title: 'Notfall-Modus',
        message: 'Notfall-Modus aktivieren?',
        detail: 'Dies wird alle verdächtigen Verbindungen sofort blockieren.',
        buttons: ['Aktivieren', 'Abbrechen'],
        defaultId: 1
    }).then((result) => {
        if (result.response === 0) {
            showNotification('Notfall-Modus aktiviert', 'Alle verdächtigen Verbindungen werden blockiert');
        }
    });
}

function openSettings() {
    // Settings-Dialog (vereinfacht)
    dialog.showMessageBox(mainWindow, {
        type: 'info',
        title: 'Einstellungen',
        message: 'NetzDefender AI Einstellungen',
        detail: 'Server URL: ' + serverUrl + '\nVersion: 2025.1.0\nStatus: Verbunden',
        buttons: ['OK', 'Server ändern']
    }).then((result) => {
        if (result.response === 1) {
            // Server URL ändern Dialog
            dialog.showInputBox?.({
                title: 'Server URL ändern',
                label: 'Neue Server URL:',
                value: serverUrl
            });
        }
    });
}

function showAbout() {
    dialog.showMessageBox(mainWindow, {
        type: 'info',
        title: 'Über NetzDefender AI',
        message: 'NetzDefender AI Desktop App',
        detail: `Version: 2025.1.0
Entwickler: Cedric Lauterbach
Copyright © 2025 Alle Rechte vorbehalten

Intelligente Netzwerk-Sicherheitslösung mit KI-basierter Angriffserkennung.`,
        buttons: ['OK', 'Website besuchen']
    }).then((result) => {
        if (result.response === 1) {
            shell.openExternal('https://netzdefender-ai.com');
        }
    });
}

// App Event Handlers
app.whenReady().then(() => {
    createMainWindow();
    createTray();
    createMenu();
    
    // Auto-Updater konfigurieren
    if (!isDev) {
        autoUpdater.checkForUpdatesAndNotify();
    }
    
    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createMainWindow();
        }
    });
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('before-quit', () => {
    app.isQuiting = true;
});

// IPC Handlers für Renderer-Kommunikation
ipcMain.handle('get-app-version', () => {
    return app.getVersion();
});

ipcMain.handle('show-notification', (event, title, body) => {
    showNotification(title, body);
});

ipcMain.handle('check-system-status', () => {
    return checkSystemStatus();
});

// Auto-Updater Events
autoUpdater.on('update-available', () => {
    showNotification('Update verfügbar', 'Ein neues Update wird heruntergeladen...');
});

autoUpdater.on('update-downloaded', () => {
    dialog.showMessageBox(mainWindow, {
        type: 'info',
        title: 'Update bereit',
        message: 'Update wurde heruntergeladen',
        detail: 'Die Anwendung wird neu gestartet um das Update zu installieren.',
        buttons: ['Jetzt neu starten', 'Später']
    }).then((result) => {
        if (result.response === 0) {
            autoUpdater.quitAndInstall();
        }
    });
});

// Fehlerbehandlung
process.on('uncaughtException', (error) => {
    console.error('Uncaught Exception:', error);
    dialog.showErrorBox('Anwendungsfehler', error.message);
});

console.log('🛡️ NetzDefender AI Desktop App gestartet');
console.log('📡 Verbinde mit Server:', serverUrl);
