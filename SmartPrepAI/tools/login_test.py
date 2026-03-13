import urllib.request, urllib.parse, http.cookiejar

BASE = 'http://127.0.0.1:5000'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# delete any existing testuser to allow fresh registration
import sqlite3
try:
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE username=?", ('testuser',))
    conn.commit()
    conn.close()
except Exception:
    pass

# register user first
print('Registering user in login_test')
reg_data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req_reg = urllib.request.Request(BASE + '/register', data=reg_data)
resp_reg = opener.open(req_reg)
print('   register status', resp_reg.getcode())

print('Attempting login via script')
data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testpass'}).encode()
req = urllib.request.Request(BASE + '/login', data=data)
resp = opener.open(req)
print('Response code', resp.getcode())
print('Final URL', resp.geturl())
print('Set-cookie header', resp.getheader('Set-Cookie'))
print('Cookies captured', list(cj))

# try dashboard
req2 = urllib.request.Request(BASE + '/dashboard')
resp2 = opener.open(req2)
print('Dashboard code', resp2.getcode())
html = resp2.read().decode('utf-8')
print('Dashboard contains Dashboard word?', 'Dashboard' in html)
