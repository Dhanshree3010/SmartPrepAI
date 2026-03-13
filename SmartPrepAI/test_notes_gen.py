import sqlite3
from ai_notes.generator import generate_notes

# Get RSA content from DB
conn = sqlite3.connect('database.db')
cursor = conn.cursor()
cursor.execute("SELECT content FROM syllabus_notes WHERE topic = 'RSA Algorithm'")
result = cursor.fetchone()
conn.close()

if result:
    content = result[0]
    print('Database content:')
    print(repr(content))
    print('\nGenerated notes:')
    notes = generate_notes('RSA Algorithm', syllabus_text=content)
    print(notes[:1500])
else:
    print('No content found')