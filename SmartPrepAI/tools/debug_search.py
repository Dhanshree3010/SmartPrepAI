import sqlite3, re

def debug(query):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    kw = [w for w in re.findall(r"[a-zA-Z0-9]+", query.lower())]
    print('keywords', kw)
    cursor.execute("SELECT topic, content, subject FROM syllabus_notes WHERE LOWER(topic) LIKE LOWER(?)", (f"%{query}%",))
    print('partial', cursor.fetchone())
    cursor.execute("SELECT topic, content, subject FROM syllabus_notes")
    for t, c, s in cursor.fetchall():
        combined = (t + ' ' + (c or '')).lower()
        if all(k in combined for k in kw):
            print('found in scan', t)
            break
    conn.close()

if __name__ == '__main__':
    debug('Algorithm RSA')
    debug('RSA Algorithm')
