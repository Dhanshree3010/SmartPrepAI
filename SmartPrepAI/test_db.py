#!/usr/bin/env python3
"""Quick test to check database state."""

import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Check notes_history table
cursor.execute('SELECT COUNT(*) FROM notes_history')
count = cursor.fetchone()[0]
print(f'Total notes in database: {count}')

if count > 0:
    cursor.execute('SELECT id, topic, LENGTH(notes) as notes_len, created_at FROM notes_history ORDER BY created_at DESC LIMIT 5')
    for row in cursor.fetchall():
        print(f'  ID={row[0]}, Topic={row[1]}, Size={row[2]} bytes, Created={row[3]}')

# Also check users
print()
cursor.execute('SELECT COUNT(*) FROM users')
user_count = cursor.fetchone()[0]
print(f'Total users: {user_count}')

if user_count > 0:
    cursor.execute('SELECT username FROM users LIMIT 3')
    for row in cursor.fetchall():
        print(f'  Username: {row[0]}')

conn.close()
