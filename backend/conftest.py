"""
Pytest configuration and shared fixtures.
"""

import sys
from pathlib import Path

# Add backend directory to path so imports work
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

import pytest


@pytest.fixture
def sample_params():
    """Sample simulation parameters for testing."""
    return {
        "dose": 1000,
        "route": "IV",
        "vd": 50,
        "cl": 5,
        "ke": 0.1,
        "compartments": 1,
        "duration": 48,
        "time_points": 100,
        "pd_model": "emax",
        "emax": 100,
        "ec50": 10,
        "e0": 0,
    }


@pytest.fixture
def sample_drug():
    """Sample drug data for testing."""
    return {
        "name": "Test Drug",
        "category": "Antibiotic",
        "vd": 50,
        "cl": 5,
        "ka": 1.5,
        "route": "IV",
        "therapeutic_min": 5,
        "therapeutic_max": 20,
        "toxic_threshold": 30,
        "dosing_interval": 12,
        "adverse_effects": "Nausea, headache",
    }
