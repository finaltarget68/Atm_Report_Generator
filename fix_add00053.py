import sqlite3

conn = sqlite3.connect('atm_reports.db')
cursor = conn.cursor()

try:
    # Update both branch name and ATM name for ADD00053
    cursor.execute("""
        UPDATE atms 
        SET branch_name = 'DD MAIN',
            atm_name = 'DIREDAWA TRANSPORT OFFICE'
        WHERE terminal_id = 'ADD00053'
    """)
    conn.commit()
    print("ADD00053 updated successfully!")
    print("Branch: DD MAIN")
    print("ATM: DIREDAWA TRANSPORT OFFICE")
    
except sqlite3.Error as e:
    print(f"Error updating ATM: {e}")
finally:
    conn.close()
