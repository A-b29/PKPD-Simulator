"""
Simulation-history service — create/read/delete persisted simulations.
"""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import SimulationRecord


def save_simulation(
    db: Session,
    parameters: dict,
    results: dict,
    label: str = "",
    drug_name: str = "",
) -> SimulationRecord:
    """Persist a simulation's parameters and results, returning the record."""
    record = SimulationRecord(
        label=label,
        drug_name=drug_name,
        parameters=parameters,
        results=results,
        cmax=results.get("cmax"),
        auc=results.get("auc"),
        half_life=results.get("half_life"),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def list_simulations(db: Session, limit: int = 50, offset: int = 0) -> List[SimulationRecord]:
    """Return saved simulations, newest first."""
    stmt = (
        select(SimulationRecord)
        .order_by(SimulationRecord.created_at.desc(), SimulationRecord.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt).all())


def get_simulation(db: Session, record_id: int) -> Optional[SimulationRecord]:
    """Fetch a single saved simulation by id, or None."""
    return db.get(SimulationRecord, record_id)


def delete_simulation(db: Session, record_id: int) -> bool:
    """Delete a saved simulation; returns True if a row was removed."""
    record = db.get(SimulationRecord, record_id)
    if record is None:
        return False
    db.delete(record)
    db.commit()
    return True
