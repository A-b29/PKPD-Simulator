"""
Drug database loader utility.
Loads drugs from JSON file and provides convenient access methods.
"""

import json
from pathlib import Path
from typing import Dict, Optional, List


# Get the absolute path to the drugs.json file
DATA_DIR = Path(__file__).parent
DRUGS_JSON_PATH = DATA_DIR / "drugs.json"


def load_drugs_database() -> Dict:
    """
    Load drugs from JSON file.

    Returns:
        Dictionary of drugs keyed by drug name (lowercase)

    Raises:
        FileNotFoundError: If drugs.json not found
        json.JSONDecodeError: If JSON is invalid
    """
    if not DRUGS_JSON_PATH.exists():
        raise FileNotFoundError(f"Drugs database not found at {DRUGS_JSON_PATH}")

    with open(DRUGS_JSON_PATH, "r") as f:
        return json.load(f)


def get_drug(drug_name: str) -> Optional[Dict]:
    """
    Get a specific drug by name.

    Args:
        drug_name: Drug name (case-insensitive)

    Returns:
        Drug dictionary or None if not found
    """
    drugs = load_drugs_database()
    return drugs.get(drug_name.lower())


def get_all_drugs() -> Dict:
    """Get all drugs in the database."""
    return load_drugs_database()


def get_drug_names() -> List[str]:
    """Get list of all available drug names (lowercase keys)."""
    return list(load_drugs_database().keys())


def get_drugs_by_category(category: str) -> List[Dict]:
    """
    Get all drugs in a specific category.

    Args:
        category: Category name (case-insensitive)

    Returns:
        List of drug dictionaries matching category
    """
    drugs = load_drugs_database()
    category_lower = category.lower()
    return [
        drug for drug in drugs.values()
        if drug.get("category", "").lower().find(category_lower) >= 0
    ]


def validate_drug_data(drug: Dict) -> bool:
    """
    Validate that a drug has all required fields.

    Args:
        drug: Drug dictionary to validate

    Returns:
        True if valid, False otherwise
    """
    required_fields = [
        "name",
        "category",
        "vd",
        "cl",
        "ka",
        "route",
        "therapeutic_min",
        "therapeutic_max",
        "toxic_threshold",
        "dosing_interval",
        "compartments",
        "adverse_effects",
    ]
    return all(field in drug for field in required_fields)
