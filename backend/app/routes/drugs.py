"""
Drug database API endpoints.
"""

from typing import List
from fastapi import APIRouter, HTTPException
from app.data.drugs_loader import (
    get_drug,
    get_all_drugs,
    get_drug_names,
    get_drugs_by_category,
)
from app.schemas import DrugData

router = APIRouter(prefix="/api", tags=["Drugs"])


@router.get("/drugs", response_model=List[DrugData])
async def list_drugs():
    """
    Fetch all available drugs from database.

    Returns:
        List of all drugs with complete information
    """
    try:
        drugs = get_all_drugs()
        return [DrugData(**drug) for drug in drugs.values()]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load drugs: {str(e)}")


@router.get("/drugs/names", response_model=List[str])
async def get_drug_names_endpoint():
    """
    Fetch all drug names (keys).

    Returns:
        List of drug names
    """
    try:
        return get_drug_names()
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to load drug names: {str(e)}"
        )


@router.get("/drugs/search", response_model=List[DrugData])
async def search_drugs(category: str = ""):
    """
    Search drugs by category.

    Args:
        category: Category name (partial match)

    Returns:
        List of drugs matching category
    """
    try:
        if not category:
            drugs = get_all_drugs()
            return [DrugData(**drug) for drug in drugs.values()]

        drugs = get_drugs_by_category(category)
        return [DrugData(**drug) for drug in drugs]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/drugs/{drug_name}", response_model=DrugData)
async def get_drug_endpoint(drug_name: str):
    """
    Fetch specific drug by name.

    Args:
        drug_name: Drug name (case-insensitive)

    Returns:
        Drug information
    """
    try:
        drug = get_drug(drug_name)
        if drug is None:
            raise HTTPException(status_code=404, detail=f"Drug '{drug_name}' not found")
        return DrugData(**drug)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load drug: {str(e)}")
