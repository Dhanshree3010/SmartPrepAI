from dotenv import load_dotenv
import os, json, urllib.request, urllib.error

load_dotenv()
key = os.environ.get('GEMINI_API_KEY')
print('Using key:', 'SET' if key else 'MISSING')
if not key:
    raise SystemExit('GEMINI_API_KEY missing')

endpoints = [
    ("v1 text-bison", "https://generativelanguage.googleapis.com/v1/models/text-bison-001:generate"),
    ("v1beta2 text-bison", "https://generativelanguage.googleapis.com/v1beta2/models/text-bison-001:generate"),
    ("v1beta2 gemini-1.0-pro", "https://generativelanguage.googleapis.com/v1beta2/models/gemini-1.0-pro:generate"),
    ("v1 gemini-1.0-pro", "https://generativelanguage.googleapis.com/v1/models/gemini-1.0-pro:generate"),
]

payload = {
    "prompt": {"text": "Write one short sentence explaining photosynthesis."},
    "temperature": 0.2,
    "maxOutputTokens": 64
}

for name, base in endpoints:
    url = f"{base}?key={key}"
    print('\nTRYING endpoint:', name, url)
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode('utf-8')
            print('SUCCESS:', body[:1000])
            break
    except urllib.error.HTTPError as e:
        print('HTTPError:', e.code)
        try:
            print(e.read().decode())
        except Exception:
            pass
    except Exception as e:
        print('ERROR:', str(e))
