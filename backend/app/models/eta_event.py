"""ETA change history — feeds the arrival "timeline" on the dashboard."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class EtaEvent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "eta_events"

    rake_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("rakes.id", ondelete="CASCADE"), index=True
    )
    previous_eta: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    new_eta: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    delay_minutes: Mapped[int] = mapped_column(Integer, default=0)
    # EARLY | ON_TIME | DELAYED — alert emitted by the arrival monitor
    alert_type: Mapped[str] = mapped_column(String(16), default="ON_TIME")
    source: Mapped[str] = mapped_column(String(32), default="SIMULATED_FOIS")
