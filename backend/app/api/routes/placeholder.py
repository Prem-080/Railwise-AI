"""Placeholder endpoints for modules 2-4 — return mock JSON until implemented.

When you implement a module:
  1. create real routes, e.g. app/api/routes/preparation.py
  2. delete the matching placeholder below
  3. wire it in app/api/router.py
"""
from fastapi import APIRouter

from app.api.deps import DbDep, get_rake_or_404
from app.models.resource import Resource
from app.schemas.resource import ResourceOut

router = APIRouter(tags=["modules-2-4 (TODO)"])


@router.get("/resources", response_model=list[ResourceOut])
def get_resources(db: DbDep):
    """Seeded yard resources — used by Preparation Engine (module 2)."""
    return db.query(Resource).order_by(Resource.resource_type, Resource.name).all()


@router.get("/simulation")
def get_simulation(rake_id: str, db: DbDep):
    """TODO(module 3): return generated scenarios for `rake_id`."""
    get_rake_or_404(db, rake_id)
    return {"module": "simulation", "status": "placeholder", "rake_id": rake_id,
            "scenarios": []}


@router.post("/simulation/run")
def run_simulation(rake_id: str, db: DbDep):
    """TODO(module 3): run the rule-based scenario engine."""
    get_rake_or_404(db, rake_id)
    return {"module": "simulation", "action": "run", "status": "placeholder",
            "rake_id": rake_id, "scenarios": []}


@router.get("/recommendation")
def get_recommendation(rake_id: str, db: DbDep):
    """TODO(module 4): return the selected best plan + explanation."""
    get_rake_or_404(db, rake_id)
    return {"module": "recommendation", "status": "TODO", "rake_id": rake_id,
            "selected_plan": None, "confidence": 0.0, "expected_savings": 0.0,
            "explanation": "Not implemented yet."}
