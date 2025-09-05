import socket
import platform
import subprocess

def get_network_info():
    """Gibt Netzwerkinformationen aus."""
    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)
    
    print("\n" + "="*50)
    print("NETZWERK-INFORMATIONEN")
    print("="*50)
    print(f"Hostname: {hostname}")
    print(f"Lokale IP: {ip_address}")
    
    # Netzwerkschnittstellen anzeigen
    print("\nVerfügbare Netzwerkschnittstellen:")
    try:
        if platform.system() == "Windows":
            result = subprocess.run(['ipconfig', '/all'], capture_output=True, text=True)
            print(result.stdout)
        else:
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            print(result.stdout)
    except Exception as e:
        print(f"Fehler beim Abrufen der Netzwerkinformationen: {e}")
    
    print("\nHINWEIS: Stellen Sie sicher, dass Ihre Firewall eingehende Verbindungen auf Port 8080 erlaubt.")
    print("="*50 + "\n")

if __name__ == "__main__":
    get_network_info()
