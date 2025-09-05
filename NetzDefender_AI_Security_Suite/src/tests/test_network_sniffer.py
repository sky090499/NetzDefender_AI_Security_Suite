"""
Tests für den Netzwerk-Sniffer der NetzDefender AI Security Suite.
Verwendet Mock-Daten, um keine echte Netzwerkschnittstelle zu benötigen.
"""
import unittest
import time
import threading
import socket
import platform
from unittest.mock import patch, MagicMock, PropertyMock
from pathlib import Path
import sys
from dataclasses import asdict

# Pfad zum Hauptverzeichnis hinzufügen, um Importe zu ermöglichen
sys.path.append(str(Path(__file__).parent.parent))

# Mock-Klassen vor dem Import des eigentlichen Moduls
class MockPacket:
    """Mock für ein Paket-Objekt von pyshark."""
    def __init__(self, packet_data):
        self.packet_data = packet_data
        self.sniff_timestamp = time.time()
        self.transport_layer = packet_data.get('protocol', 'tcp').lower()
        self.ip = MagicMock()
        self.ip.src = packet_data.get('src_ip', '192.168.1.1')
        self.ip.dst = packet_data.get('dst_ip', '192.168.1.2')
        
        # TCP-spezifische Attribute
        self.tcp = MagicMock()
        self.tcp.srcport = str(packet_data.get('src_port', 12345))
        self.tcp.dstport = str(packet_data.get('dst_port', 80))
        self.tcp.flags_syn = '1' if packet_data.get('syn', False) else '0'
        self.tcp.flags_ack = '1' if packet_data.get('ack', False) else '0'
        self.tcp.flags_fin = '1' if packet_data.get('fin', False) else '0'
        self.tcp.flags_reset = '1' if packet_data.get('rst', False) else '0'
        
        self.length = str(packet_data.get('length', 100))
    
    def get_raw_packet(self):
        """Gibt simulierte Rohdaten zurück."""
        return self.packet_data.get('raw_data', b'TEST_PACKET_DATA')

# Mock pyshark vor dem Import des Sniffers
mock_pyshark = MagicMock()
sys.modules['pyshark'] = mock_pyshark
sys.modules['pyshark.capture'] = mock_pyshark.capture = MagicMock()
sys.modules['pyshark.capture.live_capture'] = mock_pyshark.capture.live_capture = MagicMock()

# Jetzt den Sniffer importieren
from core.network.sniffer import NetworkSniffer, PacketMetadata  # noqa: E402


class TestNetworkSniffer(unittest.TestCase):
    """Testfälle für den NetworkSniffer mit Mock-Daten."""
    
    @classmethod
    def setUpClass(cls):
        """Klassenweite Testvorbereitung."""
        cls.test_port = 54321  # Port für Testkommunikation
        cls.test_message = b"TEST_MESSAGE"
    
    def setUp(self):
        """Vorbereitung für jeden Testfall."""
        # Patch für die LiveCapture-Erstellung
        self.patcher = patch('pyshark.LiveCapture')
        self.mock_capture = self.patcher.start()
        
        # Mock für die Capture-Instanz
        self.mock_capture_instance = MagicMock()
        self.mock_capture.return_value = self.mock_capture_instance
        
        # Sniffer mit Mock initialisieren (Testmodus aktiviert)
        self.sniffer = NetworkSniffer(
            filter_expression=f"tcp port {self.test_port}",
            test_mode=True
        )
        self.received_packets = []
        
        # Callback für empfangene Pakete
        def packet_callback(packet):
            self.received_packets.append(packet)
            
        self.sniffer.add_callback(packet_callback)
    
    def tearDown(self):
        """Aufräumen nach jedem Testfall."""
        if hasattr(self, 'sniffer') and hasattr(self.sniffer, 'running') and self.sniffer.running:
            self.sniffer.stop()
        self.patcher.stop()
    
    def tearDown(self):
        """Aufräumen nach jedem Testfall."""
        if hasattr(self, 'sniffer') and self.sniffer.running:
            self.sniffer.stop()
    
    def create_test_connection(self):
        """Erstellt eine Test-TCP-Verbindung zum lokalen Host."""
        def server():
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(('127.0.0.1', self.test_port))
                s.listen()
                conn, _ = s.accept()
                conn.recv(1024)  # Warte auf Daten
                conn.sendall(b"RESPONSE")
                conn.close()
        
        server_thread = threading.Thread(target=server, daemon=True)
        server_thread.start()
        
        # Kurz warten, bis der Server bereit ist
        time.sleep(0.1)
        
        # Client-Verbindung herstellen
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('127.0.0.1', self.test_port))
        client.sendall(self.test_message)
        response = client.recv(1024)
        client.close()
        
        # Auf Server-Ende warten
        server_thread.join(timeout=1.0)
        
        return response
    
    @patch('core.network.sniffer.pyshark.LiveCapture')
    def test_packet_capture(self, mock_live_capture):
        """Testet die grundlegende Paketerfassung mit Mock-Daten."""
        # Setup Mock für LiveCapture
        mock_capture_instance = MagicMock()
        mock_live_capture.return_value = mock_capture_instance
        
        # Testdaten erstellen
        test_packet_data = {
            'src_ip': '192.168.1.1',
            'dst_ip': '192.168.1.2',
            'src_port': 12345,
            'dst_port': self.test_port,
            'protocol': 'tcp',
            'length': 100,
            'raw_data': b'TEST_PACKET_DATA',
            'syn': True,
            'ack': False
        }
        
        # Mock für die Capture-Schleife einrichten
        mock_packet = MockPacket(test_packet_data)
        mock_capture_instance.sniff_continuously.return_value = [mock_packet]
        
        # Sniffer neu initialisieren, um den Mock zu verwenden
        sniffer = NetworkSniffer(
            filter_expression=f"tcp port {self.test_port}",
            test_mode=True
        )
        
        # Callback registrieren
        received_packets = []
        def packet_callback(packet):
            received_packets.append(packet)
        sniffer.add_callback(packet_callback)
        
        # Sniffer starten
        sniffer.start()
        
        # Kurz warten, damit der Sniffer starten kann
        time.sleep(0.1)
        
        # Sniffer stoppen
        sniffer.stop()
        
        # Überprüfen, ob Pakete erfasst wurden
        self.assertGreater(len(received_packets), 0, 
                         "Es sollten Pakete erfasst worden sein")
        
        # Überprüfen der Paketdaten
        packet = received_packets[0]
        self.assertEqual(packet.src_ip, test_packet_data['src_ip'])
        self.assertEqual(packet.dst_ip, test_packet_data['dst_ip'])
        self.assertEqual(packet.src_port, test_packet_data['src_port'])
        self.assertEqual(packet.dst_port, test_packet_data['dst_port'])
        self.assertEqual(packet.protocol, test_packet_data['protocol'])
        self.assertEqual(packet.length, int(test_packet_data['length']))
        self.assertEqual(packet.raw_data, test_packet_data['raw_data'])
    
    @patch('core.network.sniffer.pyshark.LiveCapture')
    def test_start_stop(self, mock_live_capture):
        """Testet das Starten und Stoppen des Sniffers."""
        # Setup Mock für LiveCapture
        mock_capture_instance = MagicMock()
        mock_live_capture.return_value = mock_capture_instance
        
        # Event zur Synchronisation
        thread_started = threading.Event()
        
        # Mock für sniff_continuously
        def mock_sniff_continuously(*args, **kwargs):
            # Signalisiere, dass der Thread gestartet ist
            thread_started.set()
            # Kurze Pause, um sicherzustellen, dass der Test das running-Flag überprüfen kann
            time.sleep(0.1)
            return []
            
        mock_capture_instance.sniff_continuously.side_effect = mock_sniff_continuously
        
        # Sniffer initialisieren
        sniffer = NetworkSniffer(
            filter_expression=f"tcp port {self.test_port}",
            test_mode=True
        )
        
        # Setze das Capture-Objekt direkt, um sicherzustellen, dass es im Testmodus verfügbar ist
        sniffer.capture = mock_capture_instance
        
        # Überprüfen des Anfangszustands
        self.assertFalse(sniffer.running, 
                        "Sniffer sollte anfangs nicht laufen")
        
        # Sniffer starten
        sniffer.start()
        
        try:
            # Warte darauf, dass der Thread startet (mit Timeout)
            if not thread_started.wait(2.0):
                # Wenn der Thread nicht gestartet ist, überprüfen wir, ob running trotzdem gesetzt wurde
                self.assertTrue(sniffer.running, 
                              "Sniffer sollte nach dem Start laufen (auch ohne Thread-Start)")
            else:
                # Thread wurde gestartet, überprüfe das running-Flag
                self.assertTrue(sniffer.running, 
                              "Sniffer sollte nach dem Start laufen")
            
            # Überprüfen, ob die Capture-Methode aufgerufen wurde
            mock_capture_instance.sniff_continuously.assert_called_once()
            
        finally:
            # Stoppe den Sniffer in jedem Fall, auch wenn der Test fehlschlägt
            if hasattr(sniffer, 'running') and sniffer.running:
                sniffer.stop()
    
    @patch('core.network.sniffer.pyshark.LiveCapture')
    def test_error_handling(self, mock_live_capture):
        """Testet die Fehlerbehandlung des Sniffers."""
        # Setup Mock für LiveCapture
        mock_capture_instance = MagicMock()
        mock_live_capture.return_value = mock_capture_instance
        
        # Fehler beim Starten des Captures simulieren
        mock_capture_instance.sniff_continuously.side_effect = Exception("Testfehler")
        
        # Sniffer initialisieren
        sniffer = NetworkSniffer(
            filter_expression=f"tcp port {self.test_port}",
            test_mode=True
        )
        
        # Sniffer sollte den Fehler abfangen und sich sauber beenden
        sniffer.start()
        time.sleep(0.1)  # Kurz warten, bis der Fehler aufgetreten ist
        
        self.assertFalse(sniffer.running, 
                        "Sniffer sollte nach einem Fehler nicht mehr laufen")
    
    def test_packet_metadata(self):
        """Testet die Erstellung von Paket-Metadaten."""
        # Erstelle ein Testpaket mit Mock-Daten
        test_data = {
            'src_ip': '192.168.1.1',
            'dst_ip': '192.168.1.2',
            'src_port': 12345,
            'dst_port': 80,
            'protocol': 'tcp',
            'length': 100,
            'raw_data': b'TEST_DATA',
            'syn': True,
            'ack': False,
            'fin': False,
            'rst': False
        }
        
        # Mock-Paket erstellen
        packet = MockPacket(test_data)
        
        # Metadaten erstellen
        metadata = self.sniffer._process_packet(packet)
        
        # Überprüfen der Metadaten
        self.assertEqual(metadata.src_ip, test_data['src_ip'])
        self.assertEqual(metadata.dst_ip, test_data['dst_ip'])
        self.assertEqual(metadata.src_port, test_data['src_port'])
        self.assertEqual(metadata.dst_port, test_data['dst_port'])
        self.assertEqual(metadata.protocol, test_data['protocol'])
        self.assertEqual(metadata.length, test_data['length'])
        self.assertEqual(metadata.raw_data, test_data['raw_data'])
        self.assertTrue(metadata.flags['syn'])
        self.assertFalse(metadata.flags['ack'])
        self.assertFalse(metadata.flags['fin'])
        self.assertFalse(metadata.flags['rst'])
        
        # Teste die to_dict-Methode
        metadata_dict = metadata.to_dict()
        self.assertIn('timestamp', metadata_dict)
        self.assertEqual(metadata_dict['src_ip'], test_data['src_ip'])
        self.assertEqual(metadata_dict['dst_ip'], test_data['dst_ip'])
        self.assertEqual(metadata_dict['raw_data'], test_data['raw_data'].hex())
    
    @unittest.skipIf(platform.system() == 'Windows', "Interface detection not fully implemented for Windows")
    @patch('core.network.sniffer.platform.system')
    def test_interface_detection(self, mock_system):
        """Testet die automatische Schnittstellenerkennung."""
        # Sniffer im Testmodus erstellen
        sniffer = NetworkSniffer(test_mode=True)
        
        try:
            # Im Testmodus sollte immer eine Schnittstelle zurückgegeben werden
            self.assertIsNotNone(sniffer.interface, 
                              "Es sollte eine Standard-Schnittstelle zurückgegeben werden")
            self.assertNotEqual(sniffer.interface, "", 
                             "Die zurückgegebene Schnittstelle sollte nicht leer sein")
        finally:
            # Aufräumen
            sniffer.stop()


if __name__ == "__main__":
    unittest.main()
