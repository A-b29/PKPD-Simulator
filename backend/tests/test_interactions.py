"""
Tests for the drug-drug interaction database, loader, and endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.data.interactions_loader import (
    load_interactions,
    get_all_interactions,
    get_interactions_for_drug,
    check_interactions,
    _normalize,
)
from app.data.drugs_loader import load_drugs_database

client = TestClient(app)

VALID_SEVERITIES = {"major", "moderate", "minor"}


class TestInteractionData:
    def test_every_record_well_formed(self):
        for rec in load_interactions():
            for field in ("drug_a", "drug_b", "severity", "mechanism", "effect", "management"):
                assert field in rec, f"interaction missing {field}: {rec}"
            assert rec["severity"] in VALID_SEVERITIES
            assert rec["drug_a"] != rec["drug_b"]

    def test_referenced_drugs_exist_in_database(self):
        """Every interaction must reference real drugs in drugs.json."""
        drug_keys = set(load_drugs_database().keys())
        for rec in load_interactions():
            assert _normalize(rec["drug_a"]) in drug_keys, rec["drug_a"]
            assert _normalize(rec["drug_b"]) in drug_keys, rec["drug_b"]

    def test_no_duplicate_pairs(self):
        seen = set()
        for rec in load_interactions():
            pair = frozenset({_normalize(rec["drug_a"]), _normalize(rec["drug_b"])})
            assert pair not in seen, f"duplicate interaction pair: {pair}"
            seen.add(pair)

    def test_sorted_by_severity(self):
        order = {"major": 0, "moderate": 1, "minor": 2}
        sevs = [order[i["severity"]] for i in get_all_interactions()]
        assert sevs == sorted(sevs)


class TestInteractionLoader:
    def test_for_drug_is_symmetric(self):
        warfarin = get_interactions_for_drug("warfarin")
        assert len(warfarin) > 0
        for rec in warfarin:
            assert "warfarin" in (_normalize(rec["drug_a"]), _normalize(rec["drug_b"]))

    def test_check_finds_known_pair(self):
        found = check_interactions(["warfarin", "ibuprofen"])
        assert len(found) == 1
        assert found[0]["severity"] == "major"

    def test_check_ignores_unrelated_drugs(self):
        found = check_interactions(["warfarin", "ibuprofen", "levothyroxine"])
        # The warfarin/ibuprofen pair is still the only documented interaction here.
        assert len(found) == 1

    def test_check_handles_case_and_spacing(self):
        found = check_interactions(["Warfarin", "  IBUPROFEN "])
        assert len(found) == 1

    def test_check_no_interactions(self):
        assert check_interactions(["levothyroxine", "metformin"]) == []


class TestInteractionEndpoints:
    def test_list_endpoint(self):
        resp = client.get("/api/interactions")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 10
        assert data[0]["severity"] == "major"  # sorted, major first

    def test_check_endpoint(self):
        resp = client.post(
            "/api/interactions/check",
            json={"drugs": ["cyclosporine", "atorvastatin", "metformin"]},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["count"] == 1
        assert data["highest_severity"] == "major"

    def test_check_endpoint_no_interactions(self):
        resp = client.post(
            "/api/interactions/check",
            json={"drugs": ["metformin", "levothyroxine"]},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["count"] == 0
        assert data["highest_severity"] is None

    def test_check_endpoint_requires_drugs(self):
        resp = client.post("/api/interactions/check", json={"drugs": []})
        assert resp.status_code == 422

    def test_for_drug_endpoint(self):
        resp = client.get("/api/interactions/phenytoin")
        assert resp.status_code == 200
        assert len(resp.json()) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
