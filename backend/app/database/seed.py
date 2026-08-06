"""Idempotent DB bootstrap: create tables and load shared/seed JSON."""
import logging

from sqlalchemy.orm import Session

from app.database.base import Base
from app.models import Rake, Resource  # noqa: F401 — registers all tables
from app.seed.loader import load_json
from app.services.arrival_monitor.service import upsert_rake

logger = logging.getLogger(__name__)


def create_tables(engine) -> None:
    Base.metadata.create_all(bind=engine)


def seed_database(db: Session) -> None:
    """Load seed rakes + resources only when the tables are empty."""
    if db.query(Rake).count() == 0:
        data = load_json("rakes.json")
        for row in data.get("rakes") or []:
            upsert_rake(db, row)
        logger.info("Seeded %d rakes", db.query(Rake).count())

    if db.query(Resource).count() == 0:
        data = load_json("resources.json")
        for row in data.get("resources") or []:
            db.add(Resource(
                resource_type=row["type"],
                name=row["name"],
                availability=row.get("availability", "AVAILABLE"),
            ))
        db.commit()
        logger.info("Seeded %d resources", db.query(Resource).count())


def bootstrap_demo(db: Session) -> None:
    """Round 2: arrival monitoring needs no extra data on boot.
    TODO(module 2/3/4): seed prep plans / scenarios / recommendations here.
    """
