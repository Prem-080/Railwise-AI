"""Rake + ETA event DTOs (Arrival Monitoring)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.plant import PlantOut, WagonOut


class RakeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rake_number: str
    rake_type: str
    cargo_type: str
    origin: str
    destination: str
    eta: datetime
    current_location: str
    delay_minutes: int
    status: str
    avg_speed_kmph: float
    distance_km: float
    progress_percent: float
    last_track_at: datetime | None
    route_points: list[dict] | None = None
    plant: PlantOut | None
    wagons: list[WagonOut] = []

    @property
    def wagon_count(self) -> int:
        return len(self.wagons)

    @property
    def total_tonnage(self) -> float:
        return round(sum(w.tonnage for w in self.wagons), 1)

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
