import sqlite3

conn = sqlite3.connect('atm_reports.db')
cursor = conn.cursor()

try:
    # Update branch name for ADD00053
    cursor.execute("""
        UPDATE atms 
        SET branch_name = 'HURSO MILITARY TRAINING CENTER'
        WHERE terminal_id = 'ADD00053'
    """)
    conn.commit()
    print("ADD00053 branch name updated successfully!")
    
except sqlite3.Error as e:
    print(f"Error updating ATM: {e}")
finally:
    conn.close()
