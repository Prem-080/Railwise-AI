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
    first = rakes[0]
    assert {"rake_number", "current_location", "eta", "status", "plant", "wagons"} <= set(first)
    assert len(first["wagons"]) >= 40  # real wagon manifest


def test_rakes_filter_by_status(client):
    r = client.get("/api/rakes?status=DELAYED")
    assert r.status_code == 200
    assert all(x["status"] == "DELAYED" for x in r.json())


def test_rakes_filter_by_plant(client):
    r = client.get("/api/rakes?plant=NTPC-SIPAT")
    assert r.status_code == 200
    assert r.json()
    assert all(x["plant"]["code"] == "NTPC-SIPAT" for x in r.json())


def test_plants(client):
    r = client.get("/api/plants")
    assert r.status_code == 200
    plants = r.json()
    assert len(plants) >= 3
    assert {p["code"] for p in plants} >= {"NTPC-SIPAT", "CEM-KESLA", "STEEL-BHILAI"}


def test_rake_detail(client):
    rid = _first_rake_id(client)
    r = client.get(f"/api/rakes/{rid}")
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == rid
    assert body["wagons"][0]["wagon_number"]


def test_rake_not_found(client):
    assert client.get("/api/rakes/00000000-0000-0000-0000-000000000000").status_code == 404


def test_ta_timeline(client):
    rid = _first_rake_id(client)
    r = client.get(f"/api/rakes/{rid}/eta-events")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_rake_tick_updates_state(client):
    """Simulated feed packet must move the rake along its route."""
    rid = _first_rake_id(client)
    before = client.get(f"/api/rakes/{rid}").json()
    r = client.post(f"/api/rakes/{rid}/tick")
    assert r.status_code == 200
    body = r.json()
    assert body["new_status"] in {"ON_SCHEDULE", "DELAYED", "UNLOADING"}
    assert body["packet"]["current_location"]
    assert body["packet"]["distance_remaining_km"] <= before["distance_km"]
    after = client.get(f"/api/rakes/{rid}").json()
    # congestion can briefly push progress down; distance must still shrink
    assert after["distance_km"] <= before["distance_km"]


def test_advance_fleet(client):
    """The demo clock advances every active rake at once."""
    r = client.post("/api/simulation/advance?minutes=30")
    assert r.status_code == 200
    body = r.json()
    assert body["rakes_processed"] >= 4
    assert "arrivals" in body
    assert "alerts" in body


def test_dashboard(client):
    r = client.get("/api/dashboard")
    assert r.status_code == 200
    body = r.json()
    k = body["kpis"]
    assert k["active_rakes"] >= 1
    assert 0 <= k["delayed_rakes"] <= k["active_rakes"]
    assert k["wagons_in_transit"] >= 200
    assert k["tonnage_in_transit"] > 0
    assert body["incoming_rakes"]
    assert body["plants"]
    assert isinstance(body["eta_timeline"], list)


def test_placeholder_routes(client):
    assert client.get("/api/resources").status_code == 200
    rid = _first_rake_id(client)
    assert client.get(f"/api/recommendation?rake_id={rid}").status_code == 200
    # module 3 stub is served by the real simulation router
    assert client.post(f"/api/simulation/run?rake_id={rid}").status_code == 200


def _first_rake_id(client) -> str:
    return client.get("/api/rakes").json()[0]["id"]
