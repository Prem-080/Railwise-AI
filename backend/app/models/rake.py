"""Incoming freight rake — core entity for Arrival Monitoring."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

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
    rake_type: Mapped[str] = mapped_column(String(16), default="BOXN")
    cargo_type: Mapped[str] = mapped_column(String(32), default="COAL")
    origin: Mapped[str] = mapped_column(String(128))
    destination: Mapped[str] = mapped_column(String(128))

    plant_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("plants.id"), nullable=True, index=True
    )
    plant: Mapped["Plant | None"] = relationship("Plant", lazy="joined")

    wagons: Mapped[list["Wagon"]] = relationship(
        "Wagon",
        backref="rake",
        cascade="all, delete-orphan",
        lazy="joined",
        order_by="Wagon.position",
    )

    eta: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    baseline_eta: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )  # original schedule ETA — delay_minutes is measured against this
    current_location: Mapped[str] = mapped_column(String(128), default="")
    delay_minutes: Mapped[int] = mapped_column(default=0)
    status: Mapped[str] = mapped_column(String(32), default=RakeStatus.INCOMING, index=True)

    # Live GPS/tracking state (updated by the simulator feed)
    avg_speed_kmph: Mapped[float] = mapped_column(Float, default=40.0)
    distance_km: Mapped[float] = mapped_column(Float, default=0.0)  # km remaining
    progress_percent: Mapped[float] = mapped_column(Float, default=0.0)
    last_track_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    route_points: Mapped[list | None] = mapped_column(JSON, nullable=True)
    feed_interval_min: Mapped[int] = mapped_column(Integer, default=15)

    # TODO(module 2): recommended_track / recommended_tippler / recommended_crew
    # TODO(module 4): latest_recommendation_id FK -> recommendations.id


from app.models.plant import Plant  # noqa: E402
from app.models.wagon import Wagon  # noqa: E402
