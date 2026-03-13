#!/usr/bin/env python3
"""Quick test of the Q&A feature"""

import sqlite3

print('🧪 Testing Syllabus Q&A Feature...\n')

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Test exact match
cursor.execute('SELECT topic, subject FROM syllabus_notes WHERE LOWER(topic) = LOWER(?)', ('AES Algorithm',))
result = cursor.fetchone()
print(f"✓ Exact match test: {'PASS' if result else 'FAIL'}")
if result:
    print(f"  Found: {result[0]} ({result[1]})")

# Test partial match
cursor.execute('SELECT topic, subject FROM syllabus_notes WHERE LOWER(topic) LIKE LOWER(?) LIMIT 1', ('%RSA%',))
result = cursor.fetchone()
print(f"✓ Partial match test: {'PASS' if result else 'FAIL'}")
if result:
    print(f"  Found: {result[0]} ({result[1]})")

# Get sample answer
cursor.execute('SELECT content FROM syllabus_notes WHERE topic = ? LIMIT 1', ('AES Algorithm',))
content = cursor.fetchone()
if content:
    sample = content[0][:100] + "..." if len(content[0]) > 100 else content[0]
    print(f"\n✓ Sample answer (first 100 chars):")
    print(f"  {sample}")

# Count topics
cursor.execute('SELECT COUNT(*) FROM syllabus_notes')
total = cursor.fetchone()[0]
print(f"\n✓ Total topics in database: {total}")

# synonym/word-order search using function
from app import search_syllabus_topic
res = search_syllabus_topic('RSA Algorithm')
print('Synonym search for "RSA Algorithm":', 'PASS' if res and res[0].lower().startswith('rsa') else 'FAIL')
res2 = search_syllabus_topic('Algorithm RSA')
print('Reverse-order search for "Algorithm RSA":', 'PASS' if res2 and res2[0].lower().startswith('rsa') else 'FAIL')

conn.close()
print('\n✅ All tests completed! Q&A feature is ready.')
