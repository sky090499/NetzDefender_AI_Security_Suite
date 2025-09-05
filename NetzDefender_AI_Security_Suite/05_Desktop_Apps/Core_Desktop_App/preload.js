// 🛡️ NetzDefender AI - Preload Script für sichere IPC-Kommunikation
// 🔒 Entwickelt von Cedric Lauterbach - 2025

const { contextBridge, ipcRenderer } = require('electron');

// Sichere API für Renderer-Prozess
contextBridge.exposeInMainWorld('electronAPI', {
    // App-Informationen
    getAppVersion: () => ipcRenderer.invoke('get-app-version'),
    
    // Benachrichtigungen
    showNotification: (title, body) => ipcRenderer.invoke('show-notification', title, body),
    
    // System-Funktionen
    checkSystemStatus: () => ipcRenderer.invoke('check-system-status'),
    
    // Plattform-Informationen
    platform: process.platform,
    
    // Event-Listener für Main-Process Events
    onUpdateAvailable: (callback) => {
        ipcRenderer.on('update-available', callback);
    },
    
    onUpdateDownloaded: (callback) => {
        ipcRenderer.on('update-downloaded', callback);
    },
    
    // Cleanup
    removeAllListeners: (channel) => {
        ipcRenderer.removeAllListeners(channel);
    }
});

// Console-Logging für Debug
console.log('🔧 NetzDefender AI Preload Script geladen');
console.log('🖥️ Plattform:', process.platform);
console.log('⚡ Electron Version:', process.versions.electron);
