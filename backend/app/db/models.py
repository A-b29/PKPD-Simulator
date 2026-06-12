"""
SQLAlchemy ORM models for persisted simulation history.
"""

from datetime import datetime, timezone

from sqlalchemy import Integer, String, Float, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SimulationRecord(Base):
    """A saved PK/PD simulation: its input parameters and key results."""

    __tablename__ = "simulations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    label: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    drug_name: Mapped[str] = mapped_column(String(255), default="", nullable=False)

    # Full request/response payloads stored as JSON for faithful reload.
    parameters: Mapped[dict] = mapped_column(JSON, nullable=False)
    results: Mapped[dict] = mapped_column(JSON, nullable=False)

    # Denormalized headline metrics for quick listing/sorting.
    cmax: Mapped[float] = mapped_column(Float, nullable=True)
    auc: Mapped[float] = mapped_column(Float, nullable=True)
    half_life: Mapped[float] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    def to_summary(self) -> dict:
        """Lightweight dict for list views (no large arrays)."""
        return {
            "id": self.id,
            "label": self.label,
            "drug_name": self.drug_name,
            "cmax": self.cmax,
            "auc": self.auc,
            "half_life": self.half_life,
            "created_at": self.created_at,
        }

    def to_detail(self) -> dict:
        """Full dict including stored parameters and results."""
        return {**self.to_summary(), "parameters": self.parameters, "results": self.results}
