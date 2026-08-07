"""Placeholder endpoints for module 4 — return mock JSON until implemented.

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


@router.get("/recommendation")
def get_recommendation(rake_id: str, db: DbDep):
    """TODO(module 4): return the selected best plan + explanation."""
    get_rake_or_404(db, rake_id)
    return {
        "module": "recommendation",
        "status": "TODO",
        "rake_id": rake_id,
        "selected_plan": None,
        "confidence": 0.0,
        "expected_savings": 0.0,
        "explanation": "Not implemented yet.",
    }
