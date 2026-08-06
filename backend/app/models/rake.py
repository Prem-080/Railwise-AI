"""Incoming freight rake — core entity for Arrival Monitoring."""
from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

# TODO(module: preparation_engine): add FK to prep plan when built


class RakeStatus:
    INCOMING = "INCOMING"
    ON_SCHEDULE = "ON_SCHEDULE"
    DELAYED = "DELAYED"
    UNLOADING = "UNLOADING"
    DEPARTED = "DEPARTED"


class Rake(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "rakes"

    rake_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    cargo_type: Mapped[str] = mapped_column(String(32), default="COAL")
    origin: Mapped[str] = mapped_column(String(128))
    destination: Mapped[str] = mapped_column(String(128))
    eta: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    current_location: Mapped[str] = mapped_column(String(128), default="")
    delay_minutes: Mapped[int] = mapped_column(default=0)
    status: Mapped[str] = mapped_column(
        String(32), default=RakeStatus.INCOMING, index=True
    )

    # Feed simulation params
    avg_speed_kmph: Mapped[float] = mapped_column(default=40.0)
    distance_km: Mapped[float] = mapped_column(default=0.0)
    feed_interval_min: Mapped[int] = mapped_column(default=30)

    # TODO(module 2): recommended_track / recommended_tippler / recommended_crew
    # TODO(module 4): latest_recommendation_id FK -> recommendations.id
