"""
Tests for Michaelis-Menten (saturable) nonlinear elimination kinetics.

Validates the characteristic behaviour that makes drugs such as phenytoin
nonlinear: near-constant (zero-order) elimination at high concentrations and a
disproportionate rise in exposure as the dose increases.
"""

import numpy as np
import pytest
from pydantic import ValidationError

from app.models.pk_models import NCompartmentModel
from app.schemas import SimulationRequest
from app.services.simulation import execute_simulation


class TestMichaelisMentenModel:
    """Model-level behaviour of saturable elimination."""

    def test_high_concentration_is_near_zero_order(self):
        """When C >> Km, dC/dt approaches -Vmax (zero-order elimination)."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 0.5, 50)
        vmax, km = 10.0, 5.0
        c = model.solve_iv_bolus(
            t, dose=5000, vd=50, ke=0,  # C0 = 100, well above Km
            elimination_model="michaelis_menten", vmax=vmax, km=km,
        )
        # Initial slope should be close to -Vmax * C0 / (Km + C0)
        c0 = 5000 / 50
        expected_slope = -vmax * c0 / (km + c0)
        slope = (c[1] - c[0]) / (t[1] - t[0])
        assert np.isclose(slope, expected_slope, rtol=0.05)

    def test_low_concentration_approximates_first_order(self):
        """When C << Km, MM elimination behaves like first-order with ke≈Vmax/Km."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 24, 200)
        vmax, km = 10.0, 100.0
        c_mm = model.solve_iv_bolus(
            t, dose=50, vd=50, ke=0,  # C0 = 1, far below Km
            elimination_model="michaelis_menten", vmax=vmax, km=km,
        )
        ke_equiv = vmax / km  # 0.1 /h
        c_linear = (50 / 50) * np.exp(-ke_equiv * t)
        assert np.allclose(c_mm, c_linear, rtol=0.05, atol=1e-3)

    def test_mm_concentration_never_negative(self):
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 100, 500)
        c = model.solve_iv_bolus(
            t, dose=2000, vd=50, ke=0,
            elimination_model="michaelis_menten", vmax=8.0, km=4.0,
        )
        assert np.all(c >= 0)
        assert not np.any(np.isnan(c))


class TestMichaelisMentenService:
    """Service-level / end-to-end nonlinear behaviour."""

    def _mm_request(self, dose):
        return SimulationRequest(
            dose=dose, route="IV", compartments=1, vd=50, cl=5,
            duration=48, time_points=300,
            elimination_model="michaelis_menten", vmax=5.0, km=10.0,
        )

    def test_disproportionate_exposure_increase(self):
        """Doubling the dose more than doubles AUC under saturable elimination."""
        low = execute_simulation(self._mm_request(500))
        high = execute_simulation(self._mm_request(1000))
        ratio = high.auc / low.auc
        assert ratio > 2.0  # nonlinear accumulation, the phenytoin hallmark

    def test_mm_requires_positive_vmax_and_km(self):
        """Selecting MM elimination without Vmax/Km is a validation error."""
        with pytest.raises(ValidationError):
            SimulationRequest(
                dose=500, route="IV", vd=50, cl=5,
                elimination_model="michaelis_menten", vmax=0, km=10,
            )
        with pytest.raises(ValidationError):
            SimulationRequest(
                dose=500, route="IV", vd=50, cl=5,
                elimination_model="michaelis_menten", vmax=5, km=0,
            )

    def test_linear_still_default(self):
        """Default elimination remains linear and unaffected by Vmax/Km fields."""
        req = SimulationRequest(dose=1000, route="IV", vd=50, cl=5,
                                duration=48, time_points=100)
        assert req.elimination_model == "linear"
        resp = execute_simulation(req)
        assert resp.cmax > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
