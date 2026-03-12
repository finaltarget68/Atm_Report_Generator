import sqlite3

def add_out_of_service_category():
    """Add 6th error category 'Out Of Service'"""
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    try:
        # Check if category already exists
        cursor.execute("SELECT name FROM error_categories WHERE name = 'Out Of Service'")
        existing = cursor.fetchone()
        
        if not existing:
            # Add category as ID 6
            cursor.execute('''
                INSERT INTO error_categories (id, name) 
                VALUES (?, ?)
            ''', (6, 'Out Of Service'))
            print("6th error category 'Out Of Service' added successfully!")
        else:
            print("'Out Of Service' category already exists!")
            
        conn.commit()
        
    except sqlite3.Error as e:
        print(f"Error adding category: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_out_of_service_category()
