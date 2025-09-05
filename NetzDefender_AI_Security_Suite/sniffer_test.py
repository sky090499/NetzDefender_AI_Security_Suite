"""
Testskript für den NetworkSniffer im Testmodus.
"""
from core.network.sniffer import NetworkSniffer, PacketMetadata
import time

def packet_callback(packet: PacketMetadata):
    """Wird für jedes empfangene Paket aufgerufen."""
    print("\n=== NEUES PAKET ERKANNT ===")
    print(f"Quelle:       {packet.src_ip}:{packet.src_port}")
    print(f"Ziel:         {packet.dst_ip}:{packet.dst_port}")
    print(f"Protokoll:    {packet.protocol.upper()}")
    print(f"Länge:        {packet.length} Bytes")
    print(f"Zeitstempel:  {time.ctime(packet.timestamp)}")
    print("Flags:")
    print(f"  - SYN: {packet.flags['syn']}")
    print(f"  - ACK: {packet.flags['ack']}")
    print(f"  - FIN: {packet.flags['fin']}")
    print(f"  - RST: {packet.flags['rst']}")
    print("="*50)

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
        print("Sniffer läuft. Warte auf Pakete... (Drücke Strg+C zum Beenden)")
        
        # Laufende Ausgabe, damit das Programm nicht sofort endet
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nBeende Sniffer...")
    finally:
        sniffer.stop()
        print("Sniffer wurde gestoppt.")

if __name__ == "__main__":
    main()
