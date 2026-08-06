"""Yard resources (tracks, tipplers, crews). Constructed for Preparation Engine."""

# TODO(module 2): Preparation Engine — this model is seeded but idle.
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Resource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resources"

    resource_type: Mapped[str] = mapped_column(String(16), index=True)  # TRACK | TIPPLER | CREW
    name: Mapped[str] = mapped_column(String(64), unique=True)
    availability: Mapped[str] = mapped_column(String(32), default="AVAILABLE")
