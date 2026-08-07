"""Module 1 — Arrival Monitoring (FULLY WORKING).

Responsibilities
  - Ingest simulated FOIS/GPS feed packets
  - Track incoming rakes + their wagon manifests per plant
  - Detect ETA changes and emit alerts (stored as EtaEvent timeline)
"""

import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.eta_event import EtaEvent
from app.models.plant import Plant
from app.models.rake import Rake, RakeStatus
from app.models.wagon import Wagon

_WAGON_TYPES = {"BOXN-HA": "BOXN", "BCNA": "BCNA", "BTPN": "BTPN"}


def list_active(db: Session, plant_code: str | None = None) -> list[Rake]:
    """All non-departed rakes ordered by arrival time (optionally per plant)."""
    active = (RakeStatus.INCOMING, RakeStatus.ON_SCHEDULE, RakeStatus.DELAYED, RakeStatus.UNLOADING)
    q = db.query(Rake).filter(Rake.status.in_(active))
    if plant_code:
        q = q.join(Plant).filter(Plant.code == plant_code)
    return q.order_by(Rake.eta).all()


def upsert_rake(db: Session, data: dict) -> Rake:
    """Create or update a rake from a seed/feed record (with wagons + plant).

    The seed JSON carries *fixed clock* ETAs — irrelevant for the demo clock.
    The schedule is anchored to boot time: schedule ETA = now + travel time
    (distance / nominal speed), baseline = that schedule, live ETA = schedule
    + the seeded delay (so seeded DELAYED/ON_SCHEDULE statuses stay truthful).
    The demo therefore always starts in the future, and delays stay bounded.
    """
    rake = db.query(Rake).filter(Rake.rake_number == data["rake_number"]).first()
    if rake is None:
        rake = Rake(rake_number=data["rake_number"])
        db.add(rake)

    plant = None
    if data.get("plant_code"):
        plant = db.query(Plant).filter(Plant.code == data["plant_code"]).first()

    for key in (
        "cargo_type",
        "origin",
        "destination",
        "current_location",
        "status",
        "delay_minutes",
        "avg_speed_kmph",
        "distance_km",
        "feed_interval_min",
        "rake_type",
        "route_points",
        "progress_percent",
    ):
        if key in data:
            setattr(rake, key, data[key])
    if "eta" in data:
        speed = max(float(data.get("avg_speed_kmph", rake.avg_speed_kmph or 40.0)), 1.0)
        travel_hours = max(rake.distance_km or 0.0, 0.0) / speed
        now = datetime.now(timezone.utc)
        schedule = now + timedelta(hours=travel_hours)
        rake.eta = schedule + timedelta(minutes=int(data.get("delay_minutes", 0)))
        if rake.baseline_eta is None:
            rake.baseline_eta = schedule
    route = data.get("route_points") or data.get("route")
    if route is not None:
        rake.route_points = [{"station": p["station"], "km": float(p["km"])} for p in route]
    if plant is not None:
        rake.plant = plant
        rake.destination = rake.destination or plant.name

    # Derive the current station from the route when the feed hasn't positioned the rake yet.
    if not rake.current_location and rake.route_points:
        points = sorted(rake.route_points, key=lambda p: p.get("km", 0), reverse=True)
        remaining = rake.distance_km or 0.0
        for point in points:
            if remaining >= point.get("km", 0):
                rake.current_location = point["station"]
                break
        if not rake.current_location:
            rake.current_location = points[-1]["station"]

    db.flush()
    if "wagon_count" in data and not rake.wagons:
        _build_wagons(db, rake, data)
    db.commit()
    db.refresh(rake)
    return rake


def _build_wagons(db: Session, rake: Rake, data: dict) -> None:
    """Generate a realistic wagon manifest for the rake (FOIS style)."""
    count = int(data.get("wagon_count", 50))
    prefix = data.get("wagon_prefix") or f"{rake.rake_type} {rake.rake_number[-4:]}"
    tonnage = float(data.get("tonnage_per_wagon", 60.0))
    wagon_type = _WAGON_TYPES.get(rake.rake_type, "BOXN")
    rng = random.Random(f"{rake.rake_number}-wagons")

    for i in range(1, count + 1):
        wagon_no = f"{prefix} {i:04d}"
        db.add(
            Wagon(
                rake_id=rake.id,
                wagon_number=wagon_no,
                position=i,
                wagon_type=wagon_type,
                cargo_type=rake.cargo_type,
                tonnage=round(tonnage * rng.uniform(0.96, 1.02), 1),
                loaded=True,
            )
        )
    db.flush()


def detect_eta_change(db: Session, rake: Rake, new_eta: datetime) -> EtaEvent | None:
    """Compare a freshly received ETA with the stored one; emit an alert if it moved.

    `delay_minutes` is measured against the rake's *baseline* schedule ETA
    (not the previous tick), so drift stays bounded and meaningful.
    """
    if new_eta.tzinfo is None:
        new_eta = new_eta.replace(tzinfo=timezone.utc)
    prev = rake.eta
    if prev is not None and prev == new_eta:
        return None

    baseline = rake.baseline_eta
    if baseline is None:
        baseline = rake.baseline_eta = prev
    if baseline is not None and baseline.tzinfo is None:
        baseline = baseline.replace(tzinfo=timezone.utc)

    if baseline is not None:
        delay_min = round((new_eta - baseline).total_seconds() / 60)
    else:
        delay_min = 0

    rake.eta = new_eta
    rake.delay_minutes = delay_min
    if rake.status in (RakeStatus.INCOMING, RakeStatus.ON_SCHEDULE, RakeStatus.DELAYED):
        rake.status = RakeStatus.DELAYED if delay_min > 0 else RakeStatus.ON_SCHEDULE

    event = EtaEvent(
        rake_id=rake.id,
        previous_eta=prev,
        new_eta=new_eta,
        delay_minutes=delay_min,
        alert_type="DELAYED" if delay_min > 0 else ("EARLY" if delay_min < 0 else "ON_TIME"),
    )
    db.add(event)
    db.commit()
    db.refresh(rake)
    return event


def eta_events(db: Session, rake_id: str, limit: int = 20) -> list[EtaEvent]:
    return (
        db.query(EtaEvent)
        .filter(EtaEvent.rake_id == rake_id)
        .order_by(EtaEvent.created_at.desc())
        .limit(limit)
        .all()
    )
