"""Aggregates all route modules under the API prefix."""
from fastapi import APIRouter

from app.api.routes import dashboard, placeholder, rakes

api_router = APIRouter()
api_router.include_router(rakes.router)
api_router.include_router(dashboard.router)
api_router.include_router(placeholder.router)

__all__ = ["api_router"]
