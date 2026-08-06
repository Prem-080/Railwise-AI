"""Dashboard aggregation DTOs."""
from pydantic import BaseModel

from app.schemas.rake import EtaEventOut, RakeOut


class KpiSummary(BaseModel):
    active_rakes: int
    avg_eta_delta_min: float  # mean delay (minutes) across incoming rakes
    yard_readiness: float  # TODO(module 2): real readiness from prep plans
    delayed_rakes: int


class DashboardResponse(BaseModel):
    kpis: KpiSummary
    incoming_rakes: list[RakeOut]
    eta_timeline: list[EtaEventOut]
    # TODO(module 2): prep_plans: list[PrepPlanOut]
    # TODO(module 3): latest_scenarios: list[ScenarioOut]
    # TODO(module 4): recommendation: RecommendationOut | None
