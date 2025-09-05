"""
Test-Skript für den neuen Logger
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import log_event, log_attack

def main():
    print("=== Teste Logger-Funktionalität ===")
    
    # Teste verschiedene Log-Level
    log_event("Dies ist eine Info-Meldung", "INFO")
    log_event("Dies ist eine Warnung", "WARNING")
    log_event("Dies ist ein Fehler", "ERROR")
    
    # Teste Angriffsprotokollierung
    print("\n=== Teste Angriffsprotokollierung ===")
    log_attack("192.168.1.100", "SQL Injection", "SELECT * FROM users")
    log_attack("10.0.0.15", "XSS", "<script>alert('XSS')</script>")
    log_attack("172.16.0.5", "Brute Force", "Failed login attempts: 15")
    
    # Teste Sonderzeichen und Umlaute
    print("\n=== Teste Sonderzeichen und Umlaute ===")
    log_event("Test mit Umlauten: äöüß", "INFO")
    log_event("Test mit Sonderzeichen: !@#$%^&*()", "INFO")
    log_event("Test mit Emoji: 🚨 ALARM 🚨", "WARNING")
    
    print("\n=== Test abgeschlossen ===")
    print("Bitte überprüfen Sie die Log-Dateien im Verzeichnis 'logs/'")

if __name__ == "__main__":
    main()
