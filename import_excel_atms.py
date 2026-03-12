import pandas as pd
import sqlite3
import os

def import_excel_atms():
    """Import ATMs from Excel file and replace existing database"""
    
    excel_file = 'all atm.xlsx'
    
    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found!")
        return
    
    # Remove existing database
    if os.path.exists('atm_reports.db'):
        os.remove('atm_reports.db')
        print("Removed existing database")
    
    # Read Excel file
    try:
        print("Reading Excel file...")
        df = pd.read_excel(excel_file)
        print(f"Found {len(df)} ATMs in Excel file")
        
        # Display column names to help with debugging
        print("Column names found:", df.columns.tolist())
        
        # Try to identify columns (case insensitive)
        columns = df.columns.str.lower()
        
        # Find column indices - prioritize the correct columns
        terminal_id_col = None
        branch_col = None  
        atm_name_col = None
        
        for i, col in enumerate(columns):
            if 'terminal id.1' in col:
                terminal_id_col = df.columns[i]
            elif 'branch' in col:
                branch_col = df.columns[i]
            elif 'atm name' in col:
                atm_name_col = df.columns[i]
        
        print(f"Mapped columns: Terminal ID={terminal_id_col}, Branch={branch_col}, ATM Name={atm_name_col}")
        
        if not all([terminal_id_col, branch_col, atm_name_col]):
            print("Error: Could not identify all required columns!")
            print("Please ensure your Excel has columns for terminal ID, branch, and ATM name")
            return
        
        # Create new database
        conn = sqlite3.connect('atm_reports.db')
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE atms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                terminal_id TEXT UNIQUE NOT NULL,
                branch_name TEXT NOT NULL,
                atm_name TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE error_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE atm_errors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                terminal_id TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (terminal_id) REFERENCES atms (terminal_id),
                FOREIGN KEY (category_id) REFERENCES error_categories (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE report_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                report_type TEXT NOT NULL,
                file_path TEXT NOT NULL
            )
        ''')
        
        # Insert error categories
        categories = [
            'Lost Communication',
            'Hard Fault', 
            'Cash Out',
            'Supervisor',
            'Switch / Host Lost Communication'
        ]
        
        for category in categories:
            cursor.execute('INSERT INTO error_categories (name) VALUES (?)', (category,))
        
        # Insert ATMs from Excel
        print("Importing ATMs...")
        imported_count = 0
        
        for index, row in df.iterrows():
            try:
                # Check if any of the key fields are empty or NaN
                if (pd.isna(row[terminal_id_col]) or 
                    pd.isna(row[branch_col]) or 
                    pd.isna(row[atm_name_col]) or
                    str(row[terminal_id_col]).strip() in ['', 'NAN', 'nan'] or
                    str(row[branch_col]).strip() in ['', 'NAN', 'nan'] or
                    str(row[atm_name_col]).strip() in ['', 'NAN', 'nan']):
                    print(f"Skipping row {index + 1}: Empty data detected")
                    continue
                
                terminal_id = str(row[terminal_id_col]).strip().upper()
                branch_name = str(row[branch_col]).strip()
                atm_name = str(row[atm_name_col]).strip()
                
                cursor.execute('''
                    INSERT INTO atms (terminal_id, branch_name, atm_name) 
                    VALUES (?, ?, ?)
                ''', (terminal_id, branch_name, atm_name))
                
                imported_count += 1
                print(f"Imported: {terminal_id} - {branch_name} - {atm_name}")
                
            except Exception as e:
                print(f"Error importing row {index + 1}: {e}")
                continue
        
        conn.commit()
        conn.close()
        
        print(f"Successfully imported {imported_count} ATMs!")
        print("Database created with Excel data!")
        
        # Show sample data
        conn = sqlite3.connect('atm_reports.db')
        cursor = conn.cursor()
        cursor.execute('SELECT terminal_id, branch_name, atm_name FROM atms LIMIT 5')
        sample = cursor.fetchall()
        print("\nSample imported data:")
        for terminal_id, branch_name, atm_name in sample:
            print(f"{terminal_id} - {branch_name} - {atm_name}")
        conn.close()
        
    except Exception as e:
        print(f"Error during import: {e}")
        if os.path.exists('atm_reports.db'):
            os.remove('atm_reports.db')
            print("Cleaned up partial database")

if __name__ == "__main__":
    import_excel_atms()
