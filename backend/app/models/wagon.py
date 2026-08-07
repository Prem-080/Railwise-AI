"""Individual wagon inside a rake (real FOIS keeps wagon-level manifest)."""

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Wagon(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "wagons"

    rake_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("rakes.id", ondelete="CASCADE"), index=True
    )
    wagon_number: Mapped[str] = mapped_column(String(24), unique=True, index=True)
    position: Mapped[int] = mapped_column(Integer, default=1)  # order in rake
    wagon_type: Mapped[str] = mapped_column(String(16), default="BOXN")  # BOXN/BCNA/BTPN…
    cargo_type: Mapped[str] = mapped_column(String(32), default="COAL")
    tonnage: Mapped[float] = mapped_column(Float, default=58.0)  # loaded tonnes
    loaded: Mapped[bool] = mapped_column(Boolean, default=True)
