"""Rake endpoints — Arrival Monitoring (FULLY WORKING)."""
from fastapi import APIRouter, Query

from app.api.deps import DbDep, get_rake_or_404
from app.models.rake import Rake
from app.schemas.rake import EtaEventOut, RakeOut
from app.services.arrival_monitor import simulator
from app.services.arrival_monitor.service import eta_events

router = APIRouter(prefix="/rakes", tags=["rakes"])


@router.get("", response_model=list[RakeOut])
def get_rakes(db: DbDep, status: str | None = Query(None)):
    """List incoming rakes (optionally filtered by status)."""
    query = db.query(Rake)
    if status:
        query = query.filter(Rake.status == status.upper())
    return query.order_by(Rake.eta).all()


@router.get("/{rake_id}", response_model=RakeOut)
def get_rake(rake_id: str, db: DbDep):
    """Detail of a single rake."""
    return get_rake_or_404(db, rake_id)


@router.get("/{rake_id}/eta-events", response_model=list[EtaEventOut])
def rake_eta_timeline(rake_id: str, db: DbDep):
    """Movement / ETA-change timeline for one rake."""
    get_rake_or_404(db, rake_id)
    return eta_events(db, rake_id)


@router.post("/{rake_id}/tick", response_model=dict)
def tick_rake(rake_id: str, db: DbDep):
    """Simulate one FOIS/GPS feed packet and detect ETA drift (demo helper)."""
    rake = get_rake_or_404(db, rake_id)
    return simulator.apply_feed_step(db, rake)
