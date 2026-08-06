"""Dashboard endpoint — aggregate feed for the frontend (KPIs + rakes + timeline)."""
from fastapi import APIRouter

from app.api.deps import DbDep
from app.models.eta_event import EtaEvent
from app.schemas.dashboard import DashboardResponse, KpiSummary
from app.schemas.rake import EtaEventOut
from app.services.arrival_monitor.service import list_active

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(db: DbDep):
    rakes = list_active(db)
    delayed = sum(1 for r in rakes if r.status == "DELAYED")
    avg_delta = round(sum(r.delay_minutes for r in rakes) / max(1, len(rakes)), 1)

    # TODO(module 2): yard_readiness from the Preparation Engine's prep plans
    # TODO(module 3): latest scenario batch for the "simulation" cards.
    readiness = round(100 - delayed * 10, 1)

    timeline = (
        db.query(EtaEvent).order_by(EtaEvent.created_at.desc()).limit(10).all()
    )

    return DashboardResponse(
        kpis=KpiSummary(
            active_rakes=len(rakes),
            avg_eta_delta_min=avg_delta,
            yard_readiness=readiness,
            delayed_rakes=delayed,
        ),
        incoming_rakes=rakes,
        eta_timeline=[EtaEventOut.model_validate(e) for e in timeline],
    )
