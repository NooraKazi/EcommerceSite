from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

try:
    r = c.post('/auth/login', data={'email': 'test@example.com', 'password': 'test123'})
    print('Status:', r.status_code)
    if r.status_code != 302:
        print('Response:', r.text[:1500])
    else:
        print('Success! Redirect to:', r.headers.get('location'))
except Exception as e:
    print('Error:', str(e))
    import traceback
    traceback.print_exc()
