"""
Drug-drug interaction API endpoints.
"""

from typing import List
from fastapi import APIRouter, HTTPException

from app.data.interactions_loader import (
    get_all_interactions,
    get_interactions_for_drug,
    check_interactions,
    SEVERITY_ORDER,
)
from app.schemas import (
    DrugInteraction,
    InteractionCheckRequest,
    InteractionCheckResponse,
)

router = APIRouter(prefix="/api", tags=["Interactions"])


def _highest_severity(interactions: List[dict]):
    """Return the most severe severity label across a set of interactions."""
    if not interactions:
        return None
    return min(
        (i.get("severity", "minor") for i in interactions),
        key=lambda s: SEVERITY_ORDER.get(s, 3),
    )


@router.get("/interactions", response_model=List[DrugInteraction])
async def list_interactions():
    """List the full drug-drug interaction database (most severe first)."""
    try:
        return [DrugInteraction(**i) for i in get_all_interactions()]
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to load interactions: {str(e)}"
        )


@router.post("/interactions/check", response_model=InteractionCheckResponse)
async def check_drug_interactions(request: InteractionCheckRequest):
    """Screen a list of co-prescribed drugs for documented interactions."""
    try:
        found = check_interactions(request.drugs)
        return InteractionCheckResponse(
            interactions=[DrugInteraction(**i) for i in found],
            count=len(found),
            highest_severity=_highest_severity(found),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Interaction check failed: {str(e)}"
        )


@router.get("/interactions/{drug_name}", response_model=List[DrugInteraction])
async def interactions_for_drug(drug_name: str):
    """List all interactions involving a single drug."""
    try:
        return [DrugInteraction(**i) for i in get_interactions_for_drug(drug_name)]
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to load interactions: {str(e)}"
        )
