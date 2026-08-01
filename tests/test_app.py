# tests/test_app.py
import pytest
import json
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "message" in data
    assert "version" in data

def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_ready(client):
    response = client.get('/ready')
    assert response.status_code == 200

def test_tasks(client):
    response = client.get('/tasks')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) > 0
    assert "title" in data[0]

def test_info(client):
    response = client.get('/info')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "version" in data
