"""
Testskript für den NetworkSniffer.
Zeigt die grundlegende Funktionalität im Testmodus.
"""
import time
import logging
from core.network.sniffer import NetworkSniffer, PacketMetadata

# Logger konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('sniffer_test.log')
    ]
)
logger = logging.getLogger('sniffer_test')

def packet_callback(packet: PacketMetadata):
    """Wird für jedes empfangene Paket aufgerufen."""
    logger.info("\n=== NEUES PAKET ERKANNT ===")
    logger.info(f"Quelle:       {packet.src_ip}:{packet.src_port}")
    logger.info(f"Ziel:         {packet.dst_ip}:{packet.dst_port}")
    logger.info(f"Protokoll:    {packet.protocol.upper()}")
    logger.info(f"Länge:        {packet.length} Bytes")
    logger.info(f"Zeitstempel:  {time.ctime(packet.timestamp)}")
    logger.info("Flags:")
    logger.info(f"  - SYN: {packet.flags['syn']}")
    logger.info(f"  - ACK: {packet.flags['ack']}")
    logger.info(f"  - FIN: {packet.flags['fin']}")
    logger.info(f"  - RST: {packet.flags['rst']}")
    
    if packet.raw_data:
        try:
            # Versuche, die Rohdaten als Text zu dekodieren
            text_data = packet.raw_data.decode('utf-8', errors='replace')
            logger.info("Daten (Text):\n" + "-"*50)
            logger.info(text_data[:200] + ("..." if len(text_data) > 200 else ""))
        except UnicodeDecodeError:
            # Wenn keine Textdaten, zeige Hex-Dump
            logger.info("Daten (Hex):\n" + "-"*50)
            hex_data = ' '.join(f'{b:02x}' for b in packet.raw_data[:100])
            logger.info(hex_data + ("..." if len(packet.raw_data) > 100 else ""))
    
    logger.info("="*50 + "\n")

def main():
    print("=== Netzwerk-Sniffer Testmodus ===")
    print("Dieser Test startet den Sniffer im Testmodus mit simuliertem Verkehr.")
    print("Drücke Strg+C zum Beenden\n")
    
    # Sniffer im Testmodus starten
    sniffer = NetworkSniffer(
        interface=None,  # Automatische Erkennung
        filter_expression="tcp port 80 or tcp port 443",  # HTTP/HTTPS Verkehr
        test_mode=True   # Testmodus aktivieren
    )
    
    # Callback für empfangene Pakete registrieren
    sniffer.add_callback(packet_callback)
    
    try:
        print("Starte Sniffer...")
        sniffer.start()
        
        # Laufende Ausgabe, damit das Programm nicht sofort endet
        print("Sniffer läuft. Warte auf Pakete... (Drücke Strg+C zum Beenden)")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nBeende Sniffer...")
    finally:
        sniffer.stop()
        print("Sniffer wurde gestoppt.")
        print("Eine detaillierte Protokollierung findest du in der Datei 'sniffer_test.log'")

if __name__ == "__main__":
    main()
