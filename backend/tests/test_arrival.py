"""Tests for the working Arrival Monitoring module (SQLite, TestClient)."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_railwise.db"
os.environ["SEED_ON_STARTUP"] = "true"

import contextlib

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    for p in ("test_railwise.db", "test_railwise.db-journal"):
        with contextlib.suppress(OSError):
            os.remove(p)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_rakes_list(client):
    r = client.get("/api/rakes")
    assert r.status_code == 200
    rakes = r.json()
    assert len(rakes) >= 4
    assert {"rake_number", "current_location", "eta", "status"} <= set(rakes[0])


def test_rakes_filter_by_status(client):
    r = client.get("/api/rakes?status=DELAYED")
    assert r.status_code == 200
    assert all(x["status"] == "DELAYED" for x in r.json())


def test_rake_detail(client):
    rid = _first_rake_id(client)
    r = client.get(f"/api/rakes/{rid}")
    assert r.status_code == 200
    assert r.json()["id"] == rid


def test_rake_not_found(client):
    assert client.get("/api/rakes/00000000-0000-0000-0000-000000000000").status_code == 404


def test_ta_timeline(client):
    rid = _first_rake_id(client)
    r = client.get(f"/api/rakes/{rid}/eta-events")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_rake_tick_updates_state(client):
    """Simulated feed packet may move ETA/location; events/status must remain valid."""
    rid = _first_rake_id(client)
    before = client.get(f"/api/rakes/{rid}").json()
    r = client.post(f"/api/rakes/{rid}/tick")
    assert r.status_code == 200
    body = r.json()
    assert body["new_status"] in {"ON_SCHEDULE", "DELAYED"}
    assert body["packet"]["current_location"]
    after = client.get(f"/api/rakes/{rid}").json()
    assert after["current_location"] != before["current_location"] or after["eta"]


def test_dashboard(client):
    r = client.get("/api/dashboard")
    assert r.status_code == 200
    body = r.json()
    k = body["kpis"]
    assert k["active_rakes"] >= 1
    assert k["delayed_rakes"] >= 1
    assert body["incoming_rakes"]
    assert isinstance(body["eta_timeline"], list)


def test_placeholder_routes(client):
    assert client.get("/api/resources").status_code == 200
    rid = _first_rake_id(client)
    assert client.get(f"/api/simulation?rake_id={rid}").status_code == 200
    assert client.post(f"/api/simulation/run?rake_id={rid}").status_code == 200
    assert client.get(f"/api/recommendation?rake_id={rid}").status_code == 200


def _first_rake_id(client) -> str:
    return client.get("/api/rakes").json()[0]["id"]
