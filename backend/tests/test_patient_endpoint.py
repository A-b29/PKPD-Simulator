"""
HTTP-level tests for the patient covariate endpoint.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestCovariateEndpoint:
    def test_covariate_adjustment_endpoint(self):
        resp = client.post(
            "/api/patient/covariates",
            json={
                "vd": 50,
                "cl": 5,
                "covariates": {
                    "weight": 140,
                    "age": 40,
                    "sex": "male",
                },
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["adjusted_vd"] == pytest.approx(50 * 2 ** 1.0, rel=1e-6)
        assert data["adjusted_cl"] == pytest.approx(5 * 2 ** 0.75, rel=1e-6)
        # Vd scales with weight^1 but CL only with weight^0.75, so ke falls and
        # half-life lengthens for a larger patient.
        assert data["adjusted_half_life"] > data["original_half_life"]

    def test_invalid_sex_rejected(self):
        resp = client.post(
            "/api/patient/covariates",
            json={"vd": 50, "cl": 5, "covariates": {"sex": "other"}},
        )
        assert resp.status_code == 422

    def test_crcl_estimated_from_creatinine(self):
        resp = client.post(
            "/api/patient/covariates",
            json={
                "vd": 50,
                "cl": 5,
                "covariates": {
                    "weight": 70,
                    "age": 40,
                    "sex": "male",
                    "serum_creatinine": 1.0,
                },
            },
        )
        assert resp.status_code == 200
        assert resp.json()["estimated_crcl"] == pytest.approx(97.22, rel=1e-3)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
