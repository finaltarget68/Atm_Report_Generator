import sqlite3

def add_reason_column():
    """Add reason column to atm_errors table"""
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if reason column already exists
        cursor.execute("PRAGMA table_info(atm_errors)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'reason' not in columns:
            # Add reason column
            cursor.execute('''
                ALTER TABLE atm_errors 
                ADD COLUMN reason TEXT DEFAULT NULL
            ''')
            print("Reason column added to atm_errors table!")
        else:
            print("Reason column already exists!")
            
        conn.commit()
        
    except sqlite3.Error as e:
        print(f"Error adding reason column: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_reason_column()
