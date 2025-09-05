import sqlite3
from tabulate import tabulate

def print_table(conn, table_name):
    """Gibt den Inhalt einer Tabelle formatiert aus"""
    cursor = conn.cursor()
    
    # Hole alle Zeilen aus der Tabelle
    cursor.execute(f'SELECT * FROM {table_name}')
    rows = cursor.fetchall()
    
    if not rows:
        print(f"Keine Daten in Tabelle '{table_name}' gefunden.")
        return
    
    # Hole die Spaltennamen
    column_names = [description[0] for description in cursor.description]
    
    # Gib die Tabelle formatiert aus
    print(f"\n=== {table_name.upper()} ===")
    print(tabulate(rows, headers=column_names, tablefmt='grid'))

def main():
    db_path = 'instance/admin_dashboard.db'
    
    try:
        # Verbinde mit der Datenbank
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        
        # Liste aller Tabellen in der Datenbank
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"Verfügbare Tabellen: {', '.join(tables)}\n")
        
        # Inhalt jeder Tabelle anzeigen
        for table in tables:
            print_table(conn, table)
            
    except sqlite3.Error as e:
        print(f"Fehler beim Zugriff auf die Datenbank: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    main()
