"""Realistic tracking feed — the "GPS/FOIS" simulator.

A rake owns a route (ordered stations + cumulative km). Each advance step:

  * moves the rake by `speed * dt`
  * updates current station from remaining distance
  * perturbs speed (gradient, congestion, signal stops)
  * recomputes ETA from the *simulated clock* (last_track_at + dt) and the
    remaining distance, so arrivals stay on schedule as the demo clock runs
  * emits an EtaEvent when the ETA moves
  * transitions INCOMING -> UNLOADING on arrival (distance <= 0)
"""

import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.models.rake import Rake, RakeStatus
from app.services.arrival_monitor.service import detect_eta_change


def _parse_route(rake: Rake) -> list[tuple[str, float]]:
    """[(station, cumulative_km)] — last entry is the destination (0 km)."""
    if rake.route_points:
        points = sorted(rake.route_points, key=lambda p: p.get("km", 0), reverse=True)
        return [(p["station"], float(p["km"])) for p in points]
    return [("Departure", rake.distance_km or 100.0), ("Destination", 0.0)]


def _station_for(route: list[tuple[str, float]], remaining: float) -> str:
    for station, km in route:
        if remaining >= km:
            return station
    return route[-1][0]


def next_state(rake: Rake, dt_minutes: int, sim_clock: datetime) -> dict[str, Any]:
    """Deterministic-ish next movement state for a rake (no DB writes).

    `sim_clock` is the simulated "now" after this tick; ETA is anchored to it
    so arrival time = travel time from the rake's departure, not wall time.
    """
    rng = random.Random(f"{rake.rake_number}:{datetime.now(timezone.utc).hour}")
    speed = rake.avg_speed_kmph * rng.uniform(0.88, 1.06)
    if rng.random() < 0.18:  # congestion / signal stop
        speed *= 0.55

    distance = max(0.0, rake.distance_km or 0.0)
    travel_km = speed * (dt_minutes / 60.0)
    arrived = travel_km >= distance
    if arrived:
        remaining = 0.0
        eta = (
            sim_clock - timedelta(minutes=dt_minutes) + timedelta(hours=distance / max(speed, 1.0))
        )
    else:
        remaining = distance - travel_km
        eta = sim_clock + timedelta(hours=remaining / max(speed, 1.0))
    if not arrived and rng.random() < 0.25:  # line shake -45..+75 min
        eta = eta + timedelta(minutes=rng.randint(-45, 75))
    if arrived:
        remaining = 0.0

    route = _parse_route(rake)
    total_km = route[0][1] or 1.0
    progress = round((1 - remaining / total_km) * 100, 1) if total_km else 0.0

    return {
        "distance_remaining_km": round(remaining, 1),
        "progress_percent": max(0.0, min(100.0, progress)),
        "current_location": _station_for(route, remaining),
        "avg_speed_kmph": round(speed, 1),
        "eta": eta,
        "arrived": arrived,
    }


def apply_feed_step(db, rake: Rake, dt_minutes: int | None = None) -> dict:
    """Advance one rake through the simulated feed and return what changed."""
    dt = dt_minutes or rake.feed_interval_min
    base = rake.last_track_at or datetime.now(timezone.utc)
    if base.tzinfo is None:
        base = base.replace(tzinfo=timezone.utc)
    sim_clock = base + timedelta(minutes=dt)
    state = next_state(rake, dt, sim_clock)

    event = detect_eta_change(db, rake, state["eta"])

    if state["arrived"] and rake.status != RakeStatus.UNLOADING:
        rake.status = RakeStatus.UNLOADING
        rake.current_location = rake.destination
        rake.distance_km = 0.0
        rake.progress_percent = 100.0
    else:
        rake.distance_km = state["distance_remaining_km"]
        rake.progress_percent = state["progress_percent"]
        rake.current_location = state["current_location"]
        rake.avg_speed_kmph = state["avg_speed_kmph"]

    rake.last_track_at = sim_clock
    db.commit()
    db.refresh(rake)
    return {
        "packet": state,
        "alert": event.alert_type if event else None,
        "new_status": rake.status,
        "new_eta": rake.eta,
        "arrived": state["arrived"],
    }


def advance_fleet(db, minutes: int = 15) -> dict:
    """Advance every rake still in transit by `minutes` — the main demo loop.

    Rakes already UNLOADING are at the plant (simulator stops; their arrival
    ETA/delay would otherwise drift as the demo clock moves on).
    """
    from app.services.arrival_monitor.service import list_active

    rakes = [r for r in list_active(db) if r.status != RakeStatus.UNLOADING]
    results = [apply_feed_step(db, r, minutes) for r in rakes]
    return {
        "advanced_minutes": minutes,
        "rakes_processed": len(results),
        "arrivals": sum(1 for r in results if r["arrived"]),
        "alerts": [r["alert"] for r in results if r["alert"]],
    }
