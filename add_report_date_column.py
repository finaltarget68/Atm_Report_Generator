import sqlite3

def add_report_date_column():
    """Add report_date column to report_history table"""
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if report_date column already exists
        cursor.execute("PRAGMA table_info(report_history)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'report_date' not in columns:
            # Add report_date column
            cursor.execute('''
                ALTER TABLE report_history 
                ADD COLUMN report_date TEXT DEFAULT NULL
            ''')
            print("report_date column added to report_history table!")
        else:
            print("report_date column already exists!")
            
        conn.commit()
        
    except sqlite3.Error as e:
        print(f"Error adding report_date column: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_report_date_column()
