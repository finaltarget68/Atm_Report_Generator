import sqlite3
import os

def create_database():
    """Create the ATM database with sample data for 116 terminals"""
    
    # Remove existing database if it exists
    if os.path.exists('atm_reports.db'):
        os.remove('atm_reports.db')
    
    conn = sqlite3.connect('atm_reports.db')
    cursor = conn.cursor()
    
    # Create ATMs table
    cursor.execute('''
        CREATE TABLE atms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            terminal_id TEXT UNIQUE NOT NULL,
            branch_name TEXT NOT NULL
        )
    ''')
    
    # Create error_categories table
    cursor.execute('''
        CREATE TABLE error_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Create atm_errors table (current active errors)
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
    
    # Create report_history table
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
    
    # Insert sample ATM data for 116 terminals
    # Creating realistic branch names for Ethiopian banks
    branches = [
        ('ATM001', 'Dire Dawa Branch'),
        ('ATM002', 'Addis Ababa Main Branch'),
        ('ATM003', 'Mekelle Branch'),
        ('ATM004', 'Gondar Branch'),
        ('ATM005', 'Bahir Dar Branch'),
        ('ATM006', 'Hawassa Branch'),
        ('ATM007', 'Jimma Branch'),
        ('ATM008', 'Adama Branch'),
        ('ATM009', 'Shashamane Branch'),
        ('ATM010', 'Nekemte Branch'),
        ('ATM011', 'Dessie Branch'),
        ('ATM012', 'Dire Dawa Branch'),
        ('ATM013', 'Debre Berhan Branch'),
        ('ATM014', 'Debre Markos Branch'),
        ('ATM015', 'Kombolcha Branch'),
        ('ATM016', 'Weldiya Branch'),
        ('ATM017', 'Sebeta Branch'),
        ('ATM018', 'Sabian Branch'),
        ('ATM019', 'Assela Branch'),
        ('ATM020', 'Ambo Branch'),
        ('ATM021', 'Gambella Branch'),
        ('ATM022', 'Jijiga Branch'),
        ('ATM023', 'Gode Branch'),
        ('ATM024', 'Mizan Teferi Branch'),
        ('ATM025', 'Tepi Branch'),
        ('ATM026', 'Guraghe Branch'),
        ('ATM027', 'Wolayta Sodo Branch'),
        ('ATM028', 'Arba Minch Branch'),
        ('ATM029', 'Hossana Branch'),
        ('ATM030', 'Worabe Branch'),
        ('ATM031', 'Butajira Branch'),
        ('ATM032', 'Ziway Branch'),
        ('ATM033', 'Shone Branch'),
        ('ATM034', 'Bule Hora Branch'),
        ('ATM035', 'Yirgalem Branch'),
        ('ATM036', 'Dilla Branch'),
        ('ATM037', 'Boditi Branch'),
        ('ATM038', 'Sodo Branch'),
        ('ATM039', 'Alaba Branch'),
        ('ATM040', 'Hawassa University Branch'),
        ('ATM041', 'Dilla University Branch'),
        ('ATM042', 'Jimma University Branch'),
        ('ATM043', 'Mekelle University Branch'),
        ('ATM044', 'Gondar University Branch'),
        ('ATM045', 'Dechatu Branch'),
        ('ATM046', 'Kasanchis Branch'),
        ('ATM047', 'Bole Branch'),
        ('ATM048', 'CMC Branch'),
        ('ATM049', 'Mekanisa Branch'),
        ('ATM050', 'Kolfe Branch'),
        ('ATM051', 'Kirkos Branch'),
        ('ATM052', 'Arada Branch'),
        ('ATM053', 'Lideta Branch'),
        ('ATM054', 'Gullele Branch'),
        ('ATM055', 'Yeka Branch'),
        ('ATM056', 'Akaky Kaliti Branch'),
        ('ATM057', 'Nefas Silk Branch'),
        ('ATM058', 'Laga Tafo Branch'),
        ('ATM059', 'Sululta Branch'),
        ('ATM060', 'Burayu Branch'),
        ('ATM061', 'Sebeta Town Branch'),
        ('ATM062', 'Holeta Branch'),
        ('ATM063', 'Ambo Town Branch'),
        ('ATM064', 'Woliso Branch'),
        ('ATM065', 'Ginchi Branch'),
        ('ATM066', 'Guder Branch'),
        ('ATM067', 'Nekemte Town Branch'),
        ('ATM068', 'Gimbi Branch'),
        ('ATM069', 'Dembi Dolo Branch'),
        ('ATM070', 'Bedele Branch'),
        ('ATM071', 'Mettu Branch'),
        ('ATM072', 'Gore Branch'),
        ('ATM073', 'Tepi Town Branch'),
        ('ATM074', 'Mizan Branch'),
        ('ATM075', 'Maji Branch'),
        ('ATM076', 'Kefa Branch'),
        ('ATM077', 'Haramaya Branch'),
        ('ATM078', 'Harar Branch'),
        ('ATM079', 'Chiro Branch'),
        ('ATM080', 'Gelemso Branch'),
        ('ATM081', 'Mieso Branch'),
        ('ATM082', 'Dire Dawa Town Branch'),
        ('ATM083', 'Sabian Town Branch'),
        ('ATM084', 'Dilfekar Branch'),
        ('ATM085', 'Legahare Branch'),
        ('ATM086', 'Gara Muleta Branch'),
        ('ATM087', 'Chelenko Branch'),
        ('ATM088', 'Kara Kore Branch'),
        ('ATM089', 'Kemise Branch'),
        ('ATM090', 'Woldiya Town Branch'),
        ('ATM091', 'Lalibela Branch'),
        ('ATM092', 'Debre Tabor Branch'),
        ('ATM093', 'Bahir Dar Town Branch'),
        ('ATM094', 'Gorgora Branch'),
        ('ATM095', 'Debre Markos Town Branch'),
        ('ATM096', 'Finote Selam Branch'),
        ('ATM097', 'Injibara Branch'),
        ('ATM098', 'Bure Branch'),
        ('ATM099', 'Motta Branch'),
        ('ATM100', 'Debre Birhan Town Branch'),
        ('ATM101', 'Shewa Robit Branch'),
        ('ATM102', 'Kemise Town Branch'),
        ('ATM103', 'Woldiya New Branch'),
        ('ATM104', 'Alamata Branch'),
        ('ATM105', 'Korem Branch'),
        ('ATM106', 'Maichew Branch'),
        ('ATM107', 'Adigrat Branch'),
        ('ATM108', 'Axum Branch'),
        ('ATM109', 'Shire Branch'),
        ('ATM110', 'Humera Branch'),
        ('ATM111', 'Metema Branch'),
        ('ATM112', 'Gondar Town Branch'),
        ('ATM113', 'Debarq Branch'),
        ('ATM114', 'Metekel Branch'),
        ('ATM115', 'Pawe Branch'),
        ('ATM116', 'Mandura Branch')
    ]
    
    cursor.executemany('INSERT INTO atms (terminal_id, branch_name) VALUES (?, ?)', branches)
    
    conn.commit()
    conn.close()
    
    print("Database created successfully with 116 ATM terminals!")
    print("Error categories initialized!")
    print("Tables created: atms, error_categories, atm_errors, report_history")

if __name__ == "__main__":
    create_database()
