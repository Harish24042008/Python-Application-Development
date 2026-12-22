import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c


def login(client, name):
    body = {"username": name, "password": "secret123"}
    client.post("/register", json=body)
    token = client.post("/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_crud(client):
    h = login(client, "harish")
    r = client.post("/tasks", json={"title": "Learn FastAPI"}, headers=h)
    assert r.status_code == 201
    url = f"/tasks/{r.json()['id']}"
    assert client.get(url, headers=h).json()["title"] == "Learn FastAPI"
    r = client.put(url, json={"title": "Learn SQL", "done": True}, headers=h)
    assert r.json()["done"] is True
    assert len(client.get("/tasks?done=true", headers=h).json()) == 1
    assert client.delete(url, headers=h).status_code == 204
    assert client.get(url, headers=h).status_code == 404


def test_auth_and_validation(client):
    assert client.get("/tasks").status_code == 401
    h = login(client, "harish")
    assert client.post("/tasks", json={"title": "  "}, headers=h).status_code == 422
    dup = {"username": "harish", "password": "secret123"}
    assert client.post("/register", json=dup).status_code == 409
    assert client.post("/login", json={**dup, "password": "wrongpass"}).status_code == 401


def test_users_cannot_see_each_other(client):
    a, b = login(client, "alice"), login(client, "bobby")
    task = client.post("/tasks", json={"title": "private"}, headers=a).json()
    assert client.get(f"/tasks/{task['id']}", headers=b).status_code == 404
