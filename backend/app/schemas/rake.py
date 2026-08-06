"""Rake + ETA event DTOs (Arrival Monitoring)."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RakeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rake_number: str
    cargo_type: str
    origin: str
    destination: str
    eta: datetime
    current_location: str
    delay_minutes: int
    status: str
    avg_speed_kmph: float
    distance_km: float

    # TODO(module 2): readiness percent added by the Preparation Engine
    # readiness: float | None = None


class EtaEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rake_id: str
    previous_eta: datetime | None
    new_eta: datetime
    delay_minutes: int
    alert_type: str
    source: str
    created_at: datetime
