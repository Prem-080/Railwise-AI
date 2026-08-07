"""Dashboard endpoint — aggregate feed for the frontend (KPIs + plants + rakes + timeline)."""

from fastapi import APIRouter

from app.api.deps import DbDep
from app.models.eta_event import EtaEvent
from app.models.plant import Plant
from app.schemas.dashboard import DashboardResponse, KpiSummary, PlantKpi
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
    readiness = round(100 - delayed * 8, 1)

    wagons_in_transit = sum(len(r.wagons) for r in rakes)
    tonnage_in_transit = round(sum(w.tonnage for r in rakes for w in r.wagons), 1)

    plants = []
    for plant in db.query(Plant).order_by(Plant.name).all():
        p_rakes = [r for r in rakes if r.plant_id == plant.id]
        if not p_rakes:
            continue
        wagons = sum(len(r.wagons) for r in p_rakes)
        plants.append(
            PlantKpi(
                code=plant.code,
                name=plant.name,
                cargo_type=plant.cargo_type,
                rakes_inbound=len(p_rakes),
                wagons_inbound=wagons,
                tonnage_inbound=round(sum(w.tonnage for r in p_rakes for w in r.wagons), 1),
                delayed_rakes=sum(1 for r in p_rakes if r.status == "DELAYED"),
                earliest_eta=min((r.eta.isoformat() for r in p_rakes), default=None),
            )
        )

    timeline = db.query(EtaEvent).order_by(EtaEvent.created_at.desc()).limit(10).all()

    return DashboardResponse(
        kpis=KpiSummary(
            active_rakes=len(rakes),
            avg_eta_delta_min=avg_delta,
            yard_readiness=readiness,
            delayed_rakes=delayed,
            wagons_in_transit=wagons_in_transit,
            tonnage_in_transit=tonnage_in_transit,
        ),
        plants=plants,
        incoming_rakes=rakes,
        eta_timeline=[EtaEventOut.model_validate(e) for e in timeline],
    )
