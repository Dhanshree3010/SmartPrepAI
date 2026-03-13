import urllib.request
import urllib.parse
import http.cookiejar
import sqlite3
import time
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:5000'

# prepare HTTP opener with cookie jar
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# clean up any leftover test user entry so registration can succeed
try:
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username=?", ('testuser',))
    conn.commit()
    conn.close()
except Exception:
    pass

# create a test user by hitting the register endpoint; this ensures the
# same database file and hashing logic as the server are used.
print('Registering test user...')
reg_data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/register', data=reg_data)
try:
    resp = opener.open(req)
    print('Register response', resp.getcode())
except Exception as e:
    print('Registration might have failed (possibly user already exists):', e)

print('Logging in...')
data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/login', data=data)
resp = opener.open(req)
print('Login response code', resp.getcode())
print('Login URL:', resp.geturl())
print('Set-Cookie header:', resp.getheader('Set-Cookie'))

# follow redirect / visit dashboard once to ensure session cookie is set
print('Visiting dashboard to confirm login...')
req = urllib.request.Request(BASE + '/dashboard')
resp2 = opener.open(req)
dash_html = resp2.read().decode('utf-8')
print('Dashboard response code', resp2.getcode())
print('Cookies now:', list(cj))
if 'Dashboard' in dash_html or 'testuser' in dash_html:
    print('✓ Dashboard content appears, login succeeded')
else:
    print('⚠ Dashboard content missing, login may have failed')

print('Requesting notes generation...')
data = urllib.parse.urlencode({'topic': 'Calculus'}).encode()
req = urllib.request.Request(BASE + '/notes', data=data)
resp = opener.open(req)
print('Notes POST response', resp.getcode())

print('Fetching notes-display...')
req = urllib.request.Request(BASE + '/notes-display')
resp = opener.open(req)
html = resp.read().decode('utf-8')
print('Notes-display fetched, snippet:\n')
print(html[:1000])

# generate notes for a topic likely present in DB to test reuse
print('\nRequesting notes generation for DB topic RSA Algorithm...')
data = urllib.parse.urlencode({'topic': 'RSA Algorithm'}).encode()
req = urllib.request.Request(BASE + '/notes', data=data)
resp = opener.open(req)
print('Notes POST for RSA response', resp.getcode())
req = urllib.request.Request(BASE + '/notes-display')
resp = opener.open(req)
rsa_html = resp.read().decode('utf-8')
print('RSA notes snippet:\n', rsa_html[:800])
if 'Asymmetric' in rsa_html or 'RSA' in rsa_html:
    print('✓ DB notes reused/displayed')
else:
    print('⚠ DB note reuse not detected')

# Ask a follow-up question to test chat
print('Posting follow-up question...')
data = urllib.parse.urlencode({'followup': 'What is calculus?'}).encode()
req = urllib.request.Request(BASE + '/notes-display', data=data)
resp = opener.open(req)
html2 = resp.read().decode('utf-8')
print('Follow-up response snippet:', html2[:800])

# Test image upload by creating a temporary image and sending it
print('Testing image upload...')
from PIL import Image, ImageDraw
import tempfile, os
# build simple multipart body
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
img = Image.new('RGB', (200, 60), color='white')
d = ImageDraw.Draw(img)
d.text((10,10), 'Thermodynamics', fill='black')
tmp = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
img.save(tmp, format='PNG')
tmp.close()
with open(tmp.name, 'rb') as f:
    body = []
    body.append('--' + boundary)
    body.append('Content-Disposition: form-data; name="topic_syllabus"')
    body.append('')
    body.append('Thermodynamics')
    body.append('--' + boundary)
    body.append(f'Content-Disposition: form-data; name="syllabus_image"; filename="{os.path.basename(tmp.name)}"')
    body.append('Content-Type: image/png')
    body.append('')
    body.append(f.read())
    body.append('--' + boundary + '--')
    body_bytes = b'\r\n'.join([p if isinstance(p, bytes) else p.encode() for p in body])
headers = {'Content-Type': 'multipart/form-data; boundary=' + boundary}
req = urllib.request.Request(BASE + '/notes', data=body_bytes, headers=headers)
resp = opener.open(req)
print('Upload notes response', resp.getcode())
print('Cleaning up temp file', tmp.name)
os.unlink(tmp.name)
