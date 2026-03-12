import sqlite3

conn = sqlite3.connect('atm_reports.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM atms')
total = cursor.fetchone()[0]
print(f'Total ATMs in database: {total}')

cursor.execute('SELECT terminal_id, branch_name, atm_name FROM atms WHERE terminal_id LIKE "ADD002%" ORDER BY terminal_id')
new_atms = cursor.fetchall()
print('\nNewly added ATMs:')
for atm in new_atms:
    print(f'{atm[0]} - {atm[1]} - {atm[2]}')

conn.close()
