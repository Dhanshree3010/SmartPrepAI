import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()
c.execute("SELECT username, password FROM users WHERE username='testuser'")
print('testuser row:', c.fetchone())
conn.close()
