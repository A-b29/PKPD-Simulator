"""
Tests for multiple-dose / steady-state simulation.

Validates the event-based repeated-dose solver against the analytical
multiple-dose superposition formula for linear PK, and checks the
steady-state summary metrics (accumulation ratio, Css peak/trough/avg).
"""

import numpy as np
import pytest

from app.models.pk_models import NCompartmentModel
from app.schemas import SimulationRequest
from app.services.simulation import execute_simulation


class TestMultidoseModel:
    """Event-based repeated-dose solver vs. analytical superposition."""

    def test_two_dose_iv_matches_superposition(self):
        """Linear repeated IV dosing equals the sum of shifted single doses."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 481)
        dose, vd, ke, tau = 1000, 50, 0.1, 12

        multi = model.solve_multidose_1c(
            t, dose, vd, ke, route="IV", n_doses=2, dosing_interval=tau,
        )
        c0 = dose / vd
        single = c0 * np.exp(-ke * t)
        shifted = np.where(t >= tau, c0 * np.exp(-ke * np.maximum(t - tau, 0)), 0.0)
        expected = single + shifted

        assert np.allclose(multi, expected, rtol=0.02, atol=1e-3)

    def test_single_dose_path_unchanged(self):
        """n_doses=1 through the multidose solver matches the analytical bolus."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 24, 200)
        multi = model.solve_multidose_1c(
            t, dose=1000, vd=50, ke=0.1, route="IV", n_doses=1,
        )
        analytical = (1000 / 50) * np.exp(-0.1 * t)
        assert np.allclose(multi, analytical, rtol=0.02, atol=1e-3)

    def test_peak_matches_multiple_dose_formula(self):
        """Peak right after the nth dose matches the classic accumulation formula."""
        model = NCompartmentModel(n_compartments=1)
        ke, tau, n = 0.1, 8.0, 5
        t = np.linspace(0, 48, 481)  # 0.1 h grid includes t=32 (the 5th dose time)
        c = model.solve_multidose_1c(
            t, dose=1000, vd=50, ke=ke, route="IV", n_doses=n, dosing_interval=tau,
        )
        idx = int(np.argmin(np.abs(t - (n - 1) * tau)))
        c0 = 1000 / 50
        cmax_n = c0 * (1 - np.exp(-n * ke * tau)) / (1 - np.exp(-ke * tau))
        assert np.isclose(c[idx], cmax_n, rtol=0.03)


class TestMultidoseService:
    """Steady-state metrics surfaced through execute_simulation."""

    def _request(self, **overrides):
        params = dict(
            dose=500, route="IV", compartments=1, vd=50, cl=5,
            duration=96, time_points=400, n_doses=8, dosing_interval=12,
            post_duration_hours=12,
        )
        params.update(overrides)
        return SimulationRequest(**params)

    def test_multidose_flag_and_metrics_present(self):
        resp = execute_simulation(self._request())
        assert resp.is_multidose is True
        assert resp.css_max is not None
        assert resp.css_min is not None
        assert resp.css_avg is not None
        assert resp.css_max >= resp.css_avg >= resp.css_min

    def test_accumulation_ratio_matches_formula(self):
        ke, tau = 5 / 50, 12  # cl/vd
        resp = execute_simulation(self._request())
        expected_r = 1.0 / (1.0 - np.exp(-ke * tau))
        assert resp.accumulation_ratio == pytest.approx(expected_r, rel=1e-6)

    def test_accumulation_raises_trough(self):
        """Repeated dosing accumulates: multi-dose trough exceeds single-dose trough."""
        single = execute_simulation(self._request(n_doses=1, duration=12))
        multi = execute_simulation(self._request())
        # The steady-state trough should sit well above a single dose's 12 h level.
        assert multi.css_min > single.concentration[-1]

    def test_single_dose_has_no_ss_metrics(self):
        resp = execute_simulation(self._request(n_doses=1))
        assert resp.is_multidose is False
        assert resp.css_max is None
        assert resp.accumulation_ratio is None

    def test_multicompartment_multidose_superposition_runs(self):
        """Linear 2-compartment repeated dosing works via superposition."""
        resp = execute_simulation(self._request(compartments=2))
        assert resp.is_multidose is True
        assert resp.css_max > 0

    def test_mm_multidose_unsupported_for_multicompartment(self):
        """MM repeated dosing is rejected for unsupported model shapes."""
        req = self._request(
            compartments=2, elimination_model="michaelis_menten", vmax=5, km=10,
        )
        with pytest.raises(ValueError):
            execute_simulation(req)

    def test_mm_multidose_iv_accumulates(self):
        """MM repeated IV dosing integrates without error and accumulates drug."""
        req = self._request(
            elimination_model="michaelis_menten", vmax=3, km=8, n_doses=6,
        )
        resp = execute_simulation(req)
        assert resp.is_multidose is True
        assert resp.css_max > 0
        # Accumulation ratio is undefined for nonlinear kinetics.
        assert resp.accumulation_ratio is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
