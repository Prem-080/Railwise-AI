"""Plant + Wagon DTOs."""

from pydantic import BaseModel, ConfigDict


class PlantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    location: str
    cargo_type: str
    siding_count: int
    capacity_wagons: int
    unload_rate_wph: float


class WagonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rake_id: str
    wagon_number: str
    position: int
    wagon_type: str
    cargo_type: str
    tonnage: float
    loaded: bool
