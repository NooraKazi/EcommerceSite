from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

print("=== Testing register with valid data ===")
r = c.post('/auth/register', data={
    'name': 'John Doe',
    'email': 'john.doe@example.com',
    'password': 'SecurePass123',
    'confirm_password': 'SecurePass123'
}, follow_redirects=False)
print('Status:', r.status_code)
if r.status_code == 200:
    print('✅ Registered successfully!')
elif r.status_code == 302:
    print('✅ Redirected to:', r.headers.get('location'))
else:
    print('Response:', r.text[:500])

print("\n=== Testing register with mismatched passwords ===")
r2 = c.post('/auth/register', data={
    'name': 'Jane Doe',
    'email': 'jane@example.com',
    'password': 'SecurePass123',
    'confirm_password': 'DifferentPass'
}, follow_redirects=False)
print('Status:', r2.status_code)
if 'do not match' in r2.text.lower():
    print('✅ Password mismatch error shown')
else:
    print('Response snippet:', r2.text[:300])
