"""Synthetic FOIS/GPS feed — deterministic per (rake_number, hour).

No real railway API; this produces a plausible "current location + ETA" packet
that the Arrival Monitor ingests, so the demo looks alive but stays reproducible.
"""
import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.models.rake import Rake

# station -> distance remaining (km); mirrors shared/seed/locations.json
_STATIONS = {
    "Bokaro Jn": 380, "Gomoh Jn": 240, "Dhanbad": 195, "Korba": 420, "Bilaspur": 260,
    "Raigarh": 130, "Kesla": 310, "Pandurna": 160, "Nagpur": 80, "Chandrapur": 340,
    "Wardha": 210, "Bhilai": 280, "Raipur": 180, "Kota": 420, "Sawai Madhopur": 260,
    "Bundi": 110,
}


def _rng(rake: Rake) -> random.Random:
    bucket = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    return random.Random(f"{rake.rake_number}:{bucket}")


def next_packet(rake: Rake) -> dict[str, Any]:
    """Next feed packet: {current_location, eta, speed_kmph, distance_km}."""
    rng = _rng(rake)
    speed = rake.avg_speed_kmph * rng.uniform(0.85, 1.05)

    remaining = max(8.0, rake.distance_km - speed * (rake.feed_interval_min / 60.0))
    location: str = "Near Destination"
    for station, km in sorted(_STATIONS.items(), key=lambda kv: kv[1]):
        if km >= remaining:
            location = station
            break

    default_eta = datetime.now(timezone.utc) + timedelta(hours=remaining / max(speed, 1.0))
    eta = default_eta
    if rng.random() < 0.30:  # occasional line shake: -90..+90 min
        eta = default_eta + timedelta(minutes=rng.randint(-90, 90))

    return {
        "current_location": location,
        "eta": eta,
        "speed_kmh": round(speed, 1),
        "distance_km": round(remaining, 1),
    }


def apply_feed_step(db, rake: Rake) -> dict:
    """Advance one rake through the simulated feed and return what changed."""
    from app.services.arrival_monitor.service import detect_eta_change

    packet = next_packet(rake)
    event = detect_eta_change(db, rake, packet["eta"])
    rake.current_location = packet["current_location"]
    rake.distance_km = packet["distance_km"]
    rake.avg_speed_kmph = packet["speed_kmh"]
    db.commit()
    db.refresh(rake)
    return {
        "packet": packet,
        "alert": event.alert_type if event else None,
        "new_status": rake.status,
        "new_eta": rake.eta,
    }
