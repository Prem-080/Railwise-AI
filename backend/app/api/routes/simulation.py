"""Simulation endpoints — advance the fleet clock like a real FOIS feed."""

from fastapi import APIRouter, Query

from app.api.deps import DbDep
from app.schemas.rake import RakeOut
from app.services.arrival_monitor import simulator

router = APIRouter(prefix="/simulation", tags=["simulation"])


@router.get("", response_model=list[RakeOut])
def get_fleet_state(db: DbDep):
    """Snapshot of the current live fleet (all rakes)."""
    from app.models.rake import Rake

    return db.query(Rake).order_by(Rake.eta).all()


@router.post("/advance", response_model=dict)
def advance_fleet(db: DbDep, minutes: int = Query(15, ge=1, le=480)):
    """Advance the whole fleet by `minutes` of simulated movement — the demo clock."""
    return simulator.advance_fleet(db, minutes)


@router.post("/run", response_model=dict)
def run_scenario(_db: DbDep, rake_id: str | None = Query(None)):
    """TODO(module 3): real scenario engine lives here."""
    return {
        "scenario_id": None,
        "rake_id": rake_id,
        "message": "TODO(dev) module 3 — simulation engine not implemented yet",
    }
