import sqlite3
import os

def migrate_database():
    """Add ATM NAME field to existing database and update with default names"""
    
    if not os.path.exists('atm_reports.db'):
        print("Database not found. Please run database_setup.py first.")
        return
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if atm_name column already exists
        cursor.execute("PRAGMA table_info(atms)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'atm_name' not in columns:
            print("Adding atm_name column to atms table...")
            cursor.execute('ALTER TABLE atms ADD COLUMN atm_name TEXT')
            
            # Update existing ATMs with default names
            print("Updating existing ATMs with default names...")
            
            # Generate default ATM names based on terminal ID pattern
            cursor.execute('SELECT terminal_id FROM atms ORDER BY terminal_id')
            atms = cursor.fetchall()
            
            for i, (terminal_id,) in enumerate(atms, 1):
                # Create default names based on position
                if i <= 58:  # First half - Main/Branch ATMs
                    if i % 2 == 1:
                        default_name = "Main Lobby ATM"
                    else:
                        default_name = "Branch Entrance ATM"
                else:  # Second half - Various types
                    name_options = ["Drive-thru ATM", "Side Entrance ATM", "Back Office ATM", "Customer Service ATM"]
                    default_name = name_options[(i - 59) % len(name_options)]
                
                cursor.execute('UPDATE atms SET atm_name = ? WHERE terminal_id = ?', 
                             (default_name, terminal_id))
            
            conn.commit()
            print(f"Updated {len(atms)} ATMs with default names")
            
        else:
            print("atm_name column already exists")
            
        # Verify the update
        cursor.execute('SELECT COUNT(*) FROM atms WHERE atm_name IS NOT NULL')
        count = cursor.fetchone()[0]
        print(f"ATMs with names: {count}")
        
        # Show sample data
        cursor.execute('SELECT terminal_id, branch_name, atm_name FROM atms LIMIT 5')
        sample = cursor.fetchall()
        print("\nSample data:")
        for terminal_id, branch_name, atm_name in sample:
            print(f"{terminal_id} - {branch_name} - {atm_name}")
            
    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()
        print("Database migration completed!")

if __name__ == "__main__":
    migrate_database()
