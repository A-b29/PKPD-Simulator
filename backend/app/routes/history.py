"""
Simulation-history API endpoints (persistent storage).
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas import (
    SaveSimulationRequest,
    SimulationRecordSummary,
    SimulationRecordDetail,
)
from app.services.history import (
    save_simulation,
    list_simulations,
    get_simulation,
    delete_simulation,
)

router = APIRouter(prefix="/api/history", tags=["History"])


@router.post("", response_model=SimulationRecordDetail, status_code=201)
async def create_history(request: SaveSimulationRequest, db: Session = Depends(get_db)):
    """Persist a simulation (parameters + results) to history."""
    try:
        record = save_simulation(
            db,
            parameters=request.parameters,
            results=request.results,
            label=request.label,
            drug_name=request.drug_name,
        )
        return record.to_detail()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save simulation: {str(e)}")


@router.get("", response_model=List[SimulationRecordSummary])
async def list_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """List saved simulations (newest first)."""
    try:
        return [r.to_summary() for r in list_simulations(db, limit=limit, offset=offset)]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list history: {str(e)}")


@router.get("/{record_id}", response_model=SimulationRecordDetail)
async def get_history(record_id: int, db: Session = Depends(get_db)):
    """Fetch a single saved simulation by id."""
    record = get_simulation(db, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Simulation {record_id} not found")
    return record.to_detail()


@router.delete("/{record_id}", status_code=204)
async def remove_history(record_id: int, db: Session = Depends(get_db)):
    """Delete a saved simulation."""
    if not delete_simulation(db, record_id):
        raise HTTPException(status_code=404, detail=f"Simulation {record_id} not found")
    return None
