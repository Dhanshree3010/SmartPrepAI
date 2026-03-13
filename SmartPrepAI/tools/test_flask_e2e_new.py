import urllib.request
import urllib.parse
import http.cookiejar
import sqlite3
import time
from werkzeug.security import generate_password_hash
import os

BASE = 'http://127.0.0.1:5000'

# prepare HTTP opener with cookie jar
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# create a test user by hitting the register endpoint
print('Registering test user...')
reg_data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/register', data=reg_data)
try:
    resp = opener.open(req)
    print('✓ Register response', resp.getcode())
except Exception as e:
    print('Registration might have failed (possibly user already exists):', e)

# LOGIN
print('\nLogging in...')
data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/login', data=data)
resp = opener.open(req)
resp_url = resp.geturl()
print('✓ Login response code', resp.getcode())
print('  Redirected to:', resp_url)
print('  Cookies after login:', [f"{c.name}={c.value[:20]}..." for c in cj])

# Notes generation
print('\nRequesting notes generation (topic mode)...')
data = urllib.parse.urlencode({'topic': 'Calculus'}).encode()
req = urllib.request.Request(BASE + '/notes', data=data)
resp = opener.open(req)
print('✓ Notes POST response', resp.getcode())

# Display notes
print('\nFetching notes-display...')
req = urllib.request.Request(BASE + '/notes-display')
resp = opener.open(req)
html = resp.read().decode('utf-8')
print('✓ Notes-display fetched')
if 'Calculus' in html or 'notes' in html.lower():
    print('  ✓ Found notes content in response')
else:
    print('  ⚠ Notes content not found, showing first 500 chars:')
    print(html[:500])

# Follow-up question (chat)
print('\nPosting follow-up question (chat)...')
data = urllib.parse.urlencode({'followup': 'What is calculus?'}).encode()
req = urllib.request.Request(BASE + '/notes-display', data=data)
resp = opener.open(req)
html2 = resp.read().decode('utf-8')
if 'Answer' in html2 or 'calculus' in html2.lower():
    print('✓ Follow-up processed, answer found in response')
else:
    print('⚠ Follow-up response unclear')

# Image upload test
print('\nTesting image upload...')
try:
    from PIL import Image, ImageDraw
    import tempfile
    
    # create a simple text image
    img = Image.new('RGB', (200, 60), color='white')
    d = ImageDraw.Draw(img)
    d.text((10, 10), 'Thermodynamics', fill='black')
    
    # save to temp file
    tmp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
    img.save(tmp_file, format='PNG')
    tmp_file.close()
    
    # build multipart body
    boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
    body_parts = []
    body_parts.append(f'--{boundary}')
    body_parts.append('Content-Disposition: form-data; name="topic_syllabus"')
    body_parts.append('')
    body_parts.append('Thermodynamics')
    body_parts.append(f'--{boundary}')
    body_parts.append(f'Content-Disposition: form-data; name="syllabus_image"; filename="{os.path.basename(tmp_file.name)}"')
    body_parts.append('Content-Type: image/png')
    body_parts.append('')
    
    # convert parts to bytes, read image file
    body_bytes = '\r\n'.join(body_parts).encode() + b'\r\n'
    with open(tmp_file.name, 'rb') as f:
        body_bytes += f.read()
    body_bytes += f'\r\n--{boundary}--\r\n'.encode()
    
    # send request
    req = urllib.request.Request(BASE + '/notes', data=body_bytes)
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    resp = opener.open(req)
    print('✓ Upload response code', resp.getcode())
    
    # clean up
    os.unlink(tmp_file.name)
    
except ImportError:
    print('  (PIL not available, skipping image upload test)')
except Exception as e:
    print('  Error during image upload:', e)

print('\n✅ E2E test complete!')
