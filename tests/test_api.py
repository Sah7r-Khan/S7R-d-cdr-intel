import pytest
from fastapi.testclient import TestClient

from cdr_intel import api


class FakeGraph:
    def contacts_of(self, number, limit=100):
        return [{"caller": number, "receiver": "03002222222", "calls": 3, "total_duration": 90}]


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("API_KEY", "secret")
    api.app.dependency_overrides[api.get_graph] = lambda: FakeGraph()
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def test_health_is_public(client):
    assert client.get("/").json()["status"] == "ok"


def test_key_required(client):
    assert client.get("/contacts/03001111111").status_code == 401
    assert client.get("/contacts/03001111111", headers={"X-API-Key": "wrong"}).status_code == 401


def test_contacts_ok_and_validated(client):
    h = {"X-API-Key": "secret"}
    r = client.get("/contacts/%2B923001111111", headers=h)
    assert r.status_code == 200 and r.json()["number"] == "03001111111"
    assert client.get("/contacts/nonsense", headers=h).status_code == 422


def test_risk(client):
    r = client.get("/risk/03001111111?calls_per_day=150&towers=5", headers={"X-API-Key": "secret"})
    assert r.status_code == 200 and r.json()["band"] in {"low", "medium", "high"}
