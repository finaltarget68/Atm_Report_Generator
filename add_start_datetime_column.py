import sqlite3

def add_start_datetime_column():
    """Add start_datetime column to atm_errors table"""
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if start_datetime column already exists
        cursor.execute("PRAGMA table_info(atm_errors)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'start_datetime' not in columns:
            # Add start_datetime column
            cursor.execute('''
                ALTER TABLE atm_errors 
                ADD COLUMN start_datetime TEXT DEFAULT NULL
            ''')
            print("start_datetime column added to atm_errors table!")
        else:
            print("start_datetime column already exists!")
            
        conn.commit()
        
    except sqlite3.Error as e:
        print(f"Error adding start_datetime column: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_start_datetime_column()
