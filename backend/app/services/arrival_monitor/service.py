"""Module 1 — Arrival Monitoring (FULLY WORKING).

Responsibilities
  - Ingest simulated FOIS/GPS feed packets
  - Track incoming rakes
  - Detect ETA changes and emit alerts (stored as EtaEvent timeline)
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.eta_event import EtaEvent
from app.models.rake import Rake, RakeStatus


def _coerce_eta(value: str | datetime | None) -> datetime | None:
    """Accept ISO-8601 strings, datetimes, or epoch seconds."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    return None


def list_active(db: Session) -> list[Rake]:
    """All non-departed rakes ordered by arrival time."""
    active = (RakeStatus.INCOMING, RakeStatus.ON_SCHEDULE, RakeStatus.DELAYED, RakeStatus.UNLOADING)
    return db.query(Rake).filter(Rake.status.in_(active)).order_by(Rake.eta).all()


def upsert_rake(db: Session, data: dict) -> Rake:
    """Create or update a rake from a seed/feed record."""
    rake = db.query(Rake).filter(Rake.rake_number == data["rake_number"]).first()
    if rake is None:
        rake = Rake(rake_number=data["rake_number"])
        db.add(rake)

    for key in ("cargo_type", "origin", "destination", "eta", "current_location", "status",
                "delay_minutes", "avg_speed_kmph", "distance_km", "feed_interval_min"):
        if key in data:
            if key == "eta":
                eta = _coerce_eta(data[key])
                if eta is not None:
                    rake.eta = eta
            else:
                setattr(rake, key, data[key])

    db.commit()
    db.refresh(rake)
    return rake


def detect_eta_change(db: Session, rake: Rake, new_eta: datetime) -> EtaEvent | None:
    """Compare a freshly received ETA with the stored one; emit an alert if it moved."""
    if new_eta.tzinfo is None:
        new_eta = new_eta.replace(tzinfo=timezone.utc)
    prev = rake.eta
    if prev is not None and prev == new_eta:
        return None

    if prev is not None:
        if prev.tzinfo is None:
            prev = prev.replace(tzinfo=timezone.utc)
        delay_min = round((new_eta - prev).total_seconds() / 60)
    else:
        delay_min = 0

    rake.eta = new_eta
    rake.delay_minutes = delay_min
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
