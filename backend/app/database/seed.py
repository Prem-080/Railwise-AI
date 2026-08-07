"""Idempotent DB bootstrap: create tables and load shared/seed JSON."""

import logging

import sqlalchemy as sa
from sqlalchemy.orm import Session

from app.database.base import Base
from app.models import Plant, Rake, Resource, Wagon  # noqa: F401 — registers all tables
from app.seed.loader import load_json
from app.services.arrival_monitor.service import upsert_rake

logger = logging.getLogger(__name__)


def create_tables(engine) -> None:
    """Create tables; auto-reset when the schema changed (dev seed DBs only)."""
    _maybe_reset_schema(engine)
    Base.metadata.create_all(bind=engine)


def _maybe_reset_schema(engine) -> None:
    """Drop all tables if `rakes` is missing new columns (schema drift from
    earlier seeds). Safe for the demo: data is regenerated from shared/seed."""
    inspector = sa.inspect(engine)
    if not inspector.has_table("rakes"):
        return
    cols = {c["name"] for c in inspector.get_columns("rakes")}
    if {"plant_id", "rake_type", "route_points", "progress_percent", "baseline_eta"} <= cols:
        return
    logger.warning("Schema drift detected (old rakes table) — dropping all tables to reseed.")
    Base.metadata.drop_all(bind=engine)


def seed_database(db: Session) -> None:
    """Load seed plants + rakes (with wagons) + resources when tables are empty.

    Rakes are fully re-seeded on every startup: the demo clock always starts
    from a fresh, future schedule (stale/arrived rakes from previous runs are
    wiped). ETA history resets with it — fine for a demo data store.
    """
    if db.query(Plant).count() == 0:
        data = load_json("plants.json")
        for row in data.get("plants") or []:
            db.add(Plant(**row))
        db.commit()
        logger.info("Seeded %d plants", db.query(Plant).count())

    _reseed_rakes(db)

    if db.query(Resource).count() == 0:
        data = load_json("resources.json")
        for row in data.get("resources") or []:
            db.add(
                Resource(
                    resource_type=row["type"],
                    name=row["name"],
                    availability=row.get("availability", "AVAILABLE"),
                )
            )
        db.commit()
        logger.info("Seeded %d resources", db.query(Resource).count())


def _reseed_rakes(db: Session) -> None:
    """Wipe rakes (+ wagons, eta history) and reload from shared/seed JSON."""
    from app.models.eta_event import EtaEvent

    db.query(EtaEvent).delete(synchronize_session=False)
    for rake in db.query(Rake).all():
        db.delete(rake)  # cascades wagons via ORM relationship
    db.commit()

    data = load_json("rakes.json")
    for row in data.get("rakes") or []:
        upsert_rake(db, row)
    db.commit()
    logger.info("Seeded %d rakes / %d wagons", db.query(Rake).count(), db.query(Wagon).count())


def bootstrap_demo(db: Session) -> None:
    """Round 2: arrival monitoring needs no extra data on boot.
    TODO(module 2/3/4): seed prep plans / scenarios / recommendations here.
    """
