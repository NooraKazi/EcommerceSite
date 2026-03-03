from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print("Testing homepage...")
try:
    response = client.get("/")
    print(f"Status Code: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {e}")
    import traceback
    traceback.print_exc()

print("\nTesting /test endpoint...")
try:
    response = client.get("/test")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Exception: {e}")
    import traceback
    traceback.print_exc()
