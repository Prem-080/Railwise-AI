"""RailWise AI — FastAPI application entry point.

Run (from backend/):
    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.database.seed import bootstrap_demo, create_tables, seed_database
from app.database.session import SessionLocal

setup_logging()

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables(SessionLocal().bind)
    if settings.seed_on_startup:
        with SessionLocal() as db:
            seed_database(db)
            bootstrap_demo(db)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="RailWise AI — Intelligent Rail Yard Planning & Decision Support.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_prefix)

    @app.get("/health", tags=["system"])
    def health():
        return {"status": "ok", "app": settings.app_name, "version": settings.app_version}

    return app


app = create_app()
