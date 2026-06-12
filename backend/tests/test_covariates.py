"""
Tests for patient-covariate scaling (allometric size + renal function).
"""

import pytest

from app.schemas import PatientCovariates, SimulationRequest
from app.services.covariates import apply_covariates, estimate_crcl
from app.services.simulation import execute_simulation


class TestCockcroftGault:
    def test_known_value_male(self):
        """(140-40)*70 / (72*1.0) = 97.2 mL/min for a 40 yo, 70 kg male."""
        crcl = estimate_crcl(weight=70, age=40, sex="male", serum_creatinine=1.0)
        assert crcl == pytest.approx(97.22, rel=1e-3)

    def test_female_factor_applied(self):
        male = estimate_crcl(weight=70, age=40, sex="male", serum_creatinine=1.0)
        female = estimate_crcl(weight=70, age=40, sex="female", serum_creatinine=1.0)
        assert female == pytest.approx(0.85 * male, rel=1e-6)

    def test_missing_creatinine_returns_none(self):
        assert estimate_crcl(70, 40, "male", None) is None


class TestApplyCovariates:
    def test_reference_patient_is_identity(self):
        """A 70 kg patient with no renal term leaves Vd/CL essentially unchanged."""
        cov = PatientCovariates(weight=70, age=40, sex="male")
        vd, cl, info = apply_covariates(50, 5, cov)
        assert vd == pytest.approx(50, rel=1e-6)
        assert cl == pytest.approx(5, rel=1e-6)

    def test_allometric_weight_scaling(self):
        """Heavier patient -> larger Vd (exp 1.0) and CL (exp 0.75)."""
        cov = PatientCovariates(weight=140, age=40, sex="male")
        vd, cl, _ = apply_covariates(50, 5, cov)
        assert vd == pytest.approx(50 * (140 / 70) ** 1.0, rel=1e-6)
        assert cl == pytest.approx(5 * (140 / 70) ** 0.75, rel=1e-6)

    def test_renal_impairment_reduces_clearance(self):
        """Low CrCl with a fully renal drug reduces clearance."""
        healthy = PatientCovariates(weight=70, age=40, sex="male", crcl=120, renal_fraction=1.0)
        impaired = PatientCovariates(weight=70, age=40, sex="male", crcl=30, renal_fraction=1.0)
        _, cl_healthy, _ = apply_covariates(50, 5, healthy)
        _, cl_impaired, _ = apply_covariates(50, 5, impaired)
        assert cl_impaired < cl_healthy
        assert cl_impaired == pytest.approx(5 * (30 / 120), rel=1e-6)

    def test_hepatic_drug_ignores_renal_function(self):
        """renal_fraction=0 -> clearance independent of CrCl."""
        cov = PatientCovariates(weight=70, age=40, sex="male", crcl=20, renal_fraction=0.0)
        _, cl, _ = apply_covariates(50, 5, cov)
        assert cl == pytest.approx(5, rel=1e-6)

    def test_info_reports_crcl(self):
        cov = PatientCovariates(weight=70, age=40, sex="male", serum_creatinine=1.0)
        _, _, info = apply_covariates(50, 5, cov)
        assert info["crcl"] == pytest.approx(97.22, rel=1e-3)


class TestCovariatesInSimulation:
    def test_simulation_reports_adjusted_params(self):
        cov = PatientCovariates(weight=140, age=40, sex="male")
        req = SimulationRequest(
            dose=1000, route="IV", vd=50, cl=5, duration=48, time_points=100,
            covariates=cov,
        )
        resp = execute_simulation(req)
        assert resp.adjusted_vd == pytest.approx(50 * 2 ** 1.0, rel=1e-6)
        assert resp.adjusted_cl == pytest.approx(5 * 2 ** 0.75, rel=1e-6)

    def test_renal_impairment_increases_exposure(self):
        """Reduced renal clearance raises AUC for a renally-cleared drug."""
        base = SimulationRequest(
            dose=1000, route="IV", vd=50, cl=5, duration=72, time_points=200,
            post_duration_hours=12,
        )
        impaired = base.model_copy(update={
            "covariates": PatientCovariates(
                weight=70, age=70, sex="female", crcl=20, renal_fraction=1.0
            )
        })
        resp_base = execute_simulation(base)
        resp_impaired = execute_simulation(impaired)
        assert resp_impaired.auc > resp_base.auc

    def test_no_covariates_leaves_fields_none(self):
        req = SimulationRequest(dose=1000, route="IV", vd=50, cl=5,
                                duration=48, time_points=100)
        resp = execute_simulation(req)
        assert resp.adjusted_vd is None
        assert resp.adjusted_cl is None
        assert resp.estimated_crcl is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
