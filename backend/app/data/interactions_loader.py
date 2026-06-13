"""
Drug-drug interaction database loader.

Loads interaction pairs from JSON and provides lookup helpers for a single
drug or for a list of co-prescribed drugs.
"""

import json
from pathlib import Path
from typing import Dict, List

DATA_DIR = Path(__file__).parent
INTERACTIONS_JSON_PATH = DATA_DIR / "interactions.json"

SEVERITY_ORDER = {"major": 0, "moderate": 1, "minor": 2}


def _normalize(name: str) -> str:
    """Normalize a drug name to its database key form."""
    return name.strip().lower().replace(" ", "_")


def load_interactions() -> List[Dict]:
    """Load all interaction records from JSON."""
    if not INTERACTIONS_JSON_PATH.exists():
        raise FileNotFoundError(
            f"Interactions database not found at {INTERACTIONS_JSON_PATH}"
        )
    with open(INTERACTIONS_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_all_interactions() -> List[Dict]:
    """Return all interactions, sorted by severity (major first)."""
    interactions = load_interactions()
    return sorted(
        interactions, key=lambda i: SEVERITY_ORDER.get(i.get("severity", "minor"), 3)
    )


def get_interactions_for_drug(drug_name: str) -> List[Dict]:
    """Return every interaction that involves the given drug."""
    key = _normalize(drug_name)
    return [
        interaction
        for interaction in get_all_interactions()
        if key in (_normalize(interaction["drug_a"]), _normalize(interaction["drug_b"]))
    ]


def check_interactions(drug_names: List[str]) -> List[Dict]:
    """
    Find all interactions among a list of co-prescribed drugs.

    Considers every unordered pair in the list and returns the matching
    interaction records, most severe first.
    """
    keys = {_normalize(name) for name in drug_names}
    found = []
    for interaction in get_all_interactions():
        pair = {_normalize(interaction["drug_a"]), _normalize(interaction["drug_b"])}
        if pair <= keys:
            found.append(interaction)
    return found


def get_known_drug_pairs() -> List[tuple]:
    """Return the set of drug-key pairs that have a documented interaction."""
    return [
        (_normalize(i["drug_a"]), _normalize(i["drug_b"]))
        for i in load_interactions()
    ]
