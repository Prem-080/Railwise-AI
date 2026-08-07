"""Destination plants/yards — where incoming rakes unload."""

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Plant(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "plants"

    code: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    location: Mapped[str] = mapped_column(String(128))
    cargo_type: Mapped[str] = mapped_column(String(32))
    siding_count: Mapped[int] = mapped_column(Integer, default=2)
    capacity_wagons: Mapped[int] = mapped_column(Integer, default=100)
    unload_rate_wph: Mapped[float] = mapped_column(Float, default=45.0)
