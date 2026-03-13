#!/usr/bin/env python3
"""
Test Flask app with session debugging and proper cookie handling.
"""
import urllib.request
import urllib.parse
import http.cookiejar
import json

BASE = 'http://127.0.0.1:5000'

# Create cookie jar and opener
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

print("=" * 60)
print("FLASK SESSION TEST WITH PROPER COOKIE HANDLING")
print("=" * 60)

# Step 1: Register
print("\n1. Registering test user...")
reg_data = urllib.parse.urlencode({'username': 'testuser2', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/register', data=reg_data)
r = opener.open(req)
print(f"   Status: {r.getcode()}")

# Step 2: Log in
print("\n2. Logging in...")
login_data = urllib.parse.urlencode({'username': 'testuser2', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/login', data=login_data)
r = opener.open(req)
print(f"   Status: {r.getcode()}")
print(f"   Final URL: {r.geturl()}")
print(f"   Cookies: {list(cj)}")

# Step 3: Access protected route (dashboard)
print("\n3. Accessing dashboard (protected)...")
req = urllib.request.Request(BASE + '/dashboard')
r = opener.open(req)
content = r.read().decode('utf-8')
is_logged_in = 'testuser2' in content or 'Dashboard' in content
print(f"   Status: {r.getcode()}")
print(f"   URL: {r.geturl()}")
print(f"   Logged in: {'YES' if is_logged_in else 'NO'}")
if not is_logged_in:
    print(f"   Content preview: {content[:300]}")

# Step 4: Generate notes
print("\n4. Generating notes...")
notes_data = urllib.parse.urlencode({'topic': 'Algorithms'}).encode()
req = urllib.request.Request(BASE + '/notes', data=notes_data)
r = opener.open(req)
print(f"   Status: {r.getcode()}")

# Step 5: Access notes display
print("\n5. Accessing notes-display...")
req = urllib.request.Request(BASE + '/notes-display')
r = opener.open(req)
content = r.read().decode('utf-8')
has_notes = 'Algorithms' in content or 'notes' in content.lower()
print(f"   Status: {r.getcode()}")
print(f"   URL: {r.geturl()}")
print(f"   Has notes: {'YES' if has_notes else 'NO'}")
if not has_notes:
    print(f"   Content preview: {content[:300]}")

# Step 6: Ask follow-up question
print("\n6. Asking follow-up question...")
followup_data = urllib.parse.urlencode({'followup': 'What are sorting algorithms?'}).encode()
req = urllib.request.Request(BASE + '/notes-display', data=followup_data)
r = opener.open(req)
content = r.read().decode('utf-8')
has_answer = 'Answer' in content or 'answer' in content.lower()
print(f"   Status: {r.getcode()}")
print(f"   Has answer: {'YES' if has_answer else 'NO'}")
if not has_answer:
    print(f"   Preview: {content[200:500]}")

print("\n" + "=" * 60)
print("✅ Test complete")
print("=" * 60)
