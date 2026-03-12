import sqlite3

def add_hurso_militari_atm():
    """Add ADD00053 - HURSO MILITARY TRAINING CENTER to database"""
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if ATM already exists
        cursor.execute("SELECT terminal_id FROM atms WHERE terminal_id = 'ADD00053'")
        existing = cursor.fetchone()
        
        if not existing:
            # Add the ATM
            cursor.execute('''
                INSERT INTO atms (terminal_id, branch_name, atm_name) 
                VALUES (?, ?, ?)
            ''', ('ADD00053', 'HURSO MILITARY TRAINING CENTER', 'HURSO MILITARY TRAINING CENTER ATM 1'))
            print("ADD00053 - HURSO MILITARY TRAINING CENTER added successfully!")
        else:
            print("ADD00053 already exists!")
            
        conn.commit()
        
    except sqlite3.Error as e:
        print(f"Error adding ATM: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_hurso_militari_atm()
