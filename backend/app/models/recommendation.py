"""Suggested recommendation output. Constructed for Decision Support Engine."""

# TODO(module 4): Decision Support Engine — model is created for schema completeness.
from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Recommendation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "recommendations"

    rake_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("rakes.id", ondelete="CASCADE"), index=True
    )
    scenario: Mapped[str] = mapped_column(String(64), default="")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    explanation: Mapped[str] = mapped_column(Text, default="")
    expected_savings: Mapped[float] = mapped_column(Float, default=0.0)
