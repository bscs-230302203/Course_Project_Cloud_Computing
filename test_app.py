import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Task Manager" in r.data

def test_add_task(client):
    r = client.post("/tasks/add", data={"title": "New test task"},
                    follow_redirects=True)
    assert r.status_code == 200
    assert b"New test task" in r.data

def test_health_api(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"

def test_tasks_api(client):
    r = client.get("/api/tasks")
    assert r.status_code == 200
    assert isinstance(r.get_json(), list)

def test_version_api(client):
    r = client.get("/api/version")
    assert r.status_code == 200
    assert "version" in r.get_json()