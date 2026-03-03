from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

# Test with correct credentials
print("=== Testing with CORRECT credentials ===")
r = c.post('/auth/login', data={'email': 'test@example.com', 'password': 'test123'}, follow_redirects=False)
print('Status:', r.status_code)
print('Headers:', dict(r.headers))
if r.status_code == 302:
    print('✅ Redirect location:', r.headers.get('location'))
else:
    print('Response snippet:', r.text[:500])

print("\n=== Testing with WRONG credentials ===")
r2 = c.post('/auth/login', data={'email': 'test@example.com', 'password': 'wrongpassword'}, follow_redirects=False)
print('Status:', r2.status_code)
if 'error' in r2.text.lower() or 'incorrect' in r2.text.lower():
    print('✅ Error message shown in response')
else:
    print('Response snippet:', r2.text[:500])
