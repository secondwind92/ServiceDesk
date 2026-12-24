import os
os.environ.setdefault('DATABASE_URL','sqlite://')
from main import app
from fastapi.testclient import TestClient

def test_protected_routes():
    client=TestClient(app)
    for path in ['/tickets','/users','/work','/analytics']:
        assert client.get(path).status_code==401

def test_schema():
    assert '/health' in app.openapi()['paths']
