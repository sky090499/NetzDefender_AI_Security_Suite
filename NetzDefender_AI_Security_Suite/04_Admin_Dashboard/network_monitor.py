"""
Netzwerküberwachung für das Admin-Dashboard
Sammelt Netzwerkstatistiken und -informationen
"""
import psutil
import socket
import time
from datetime import datetime
import logging

class NetworkMonitor:
    def __init__(self):
        self.logger = logging.getLogger('network_monitor')
        self.stats = {
            'interfaces': {},
            'connections': [],
            'bandwidth': {},
            'last_update': None
        }
        self._last_io_counters = {}
        self._last_update_time = time.time()
        
    def get_network_interfaces(self):
        """Ermittelt alle Netzwerkschnittstellen"""
        interfaces = {}
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        for interface, addrs in addrs.items():
            interfaces[interface] = {
                'addresses': [{'family': str(addr.family), 
                              'address': addr.address,
                              'netmask': addr.netmask if hasattr(addr, 'netmask') else None}
                             for addr in addrs],
                'is_up': stats[interface].isup if interface in stats else False,
                'speed': (stats[interface].speed if hasattr(stats[interface], 'speed') 
                         and stats[interface].speed > 0 else 'N/A')
            }
        
        return interfaces
    
    def get_network_connections(self):
        """Ermittelt aktive Netzwerkverbindungen"""
        connections = []
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'NONE':
                    continue
                    
                conn_info = {
                    'family': 'IPv4' if conn.family == socket.AF_INET else 'IPv6',
                    'type': 'TCP' if conn.type == socket.SOCK_STREAM else 'UDP',
                    'local_address': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                    'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                    'status': conn.status,
                    'pid': conn.pid if conn.pid else None,
                    'process_name': psutil.Process(conn.pid).name() if conn.pid else 'System'
                }
                connections.append(conn_info)
        except Exception as e:
            self.logger.error(f"Fehler beim Abrufen der Netzwerkverbindungen: {e}")
        
        return connections
    
    def get_bandwidth_usage(self):
        """Berechnet die Bandbreitennutzung pro Schnittstelle"""
        current_io = psutil.net_io_counters(pernic=True)
        current_time = time.time()
        time_diff = current_time - self._last_update_time
        
        bandwidth = {}
        
        for interface, io in current_io.items():
            if interface not in self._last_io_counters:
                self._last_io_counters[interface] = io
                continue
                
            last_io = self._last_io_counters[interface]
            
            # Berechne Differenz in Bytes pro Sekunde
            bytes_sent_per_sec = (io.bytes_sent - last_io.bytes_sent) / time_diff
            bytes_recv_per_sec = (io.bytes_recv - last_io.bytes_recv) / time_diff
            
            bandwidth[interface] = {
                'bytes_sent': io.bytes_sent,
                'bytes_recv': io.bytes_recv,
                'bytes_sent_per_sec': bytes_sent_per_sec,
                'bytes_recv_per_sec': bytes_recv_per_sec,
                'packets_sent': io.packets_sent,
                'packets_recv': io.packets_recv,
                'errors_in': io.errin,
                'errors_out': io.errout,
                'drops_in': io.dropin,
                'drops_out': io.dropout
            }
            
            # Aktualisiere die letzten Zählerwerte
            self._last_io_counters[interface] = io
        
        self._last_update_time = current_time
        return bandwidth
    
    def get_network_stats(self):
        """Sammelt alle Netzwerkstatistiken"""
        try:
            stats = {
                'interfaces': self.get_network_interfaces(),
                'connections': self.get_network_connections(),
                'bandwidth': self.get_bandwidth_usage(),
                'last_update': datetime.now().isoformat()
            }
            self.stats = stats
            return stats
        except Exception as e:
            self.logger.error(f"Fehler beim Sammeln der Netzwerkstatistiken: {e}")
            return self.stats  # Gib die letzten bekannten Statistiken zurück

# Singleton-Instanz
network_monitor = NetworkMonitor()

def get_network_stats():
    """Hilfsfunktion zum Abrufen der Netzwerkstatistiken"""
    return network_monitor.get_network_stats()
