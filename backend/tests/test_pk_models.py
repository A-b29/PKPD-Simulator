"""
Pytest tests for pharmacokinetic models.

Tests validate mathematical models against known analytical solutions
and expected pharmacological behavior.
"""

import pytest
import numpy as np
from app.models.pk_models import HarmonicsModel, NCompartmentModel, PDModel


class TestHarmonicsModel:
    """Test harmonic parameter modulation."""

    def test_harmonics_disabled_returns_base_value(self):
        """When harmonics disabled, should return base value."""
        t = np.linspace(0, 24, 100)
        base_value = 10.0
        result = HarmonicsModel.apply_harmonic(
            base_value, t, harmonic_enabled=False
        )
        assert np.allclose(result, base_value)

    def test_harmonics_zero_amplitude_returns_base_value(self):
        """With zero amplitude, should return base value."""
        t = np.linspace(0, 24, 100)
        base_value = 10.0
        result = HarmonicsModel.apply_harmonic(
            base_value, t, harmonic_enabled=True, harmonic_amplitude=0.0
        )
        assert np.allclose(result, base_value)

    def test_harmonics_oscillates_around_base(self):
        """Harmonics should oscillate around base value."""
        t = np.linspace(0, 10, 1000)  # Use longer period to average out phase
        base_value = 50.0
        amplitude = 0.3
        result = HarmonicsModel.apply_harmonic(
            base_value,
            t,
            harmonic_enabled=True,
            harmonic_amplitude=amplitude,
        )
        # Mean should be close to base value (within 5% over full cycles)
        assert np.abs(np.mean(result) - base_value) < base_value * 0.05
        # Min should be approximately base * (1 - amplitude)
        assert np.abs(np.min(result) - base_value * (1 - amplitude)) < base_value * 0.02
        # Max should be approximately base * (1 + amplitude)
        assert np.abs(np.max(result) - base_value * (1 + amplitude)) < base_value * 0.02


class TestOneCompartmentIVBolus:
    """Test 1-compartment IV bolus against analytical solution."""

    def test_one_compartment_matches_analytical_solution(self):
        """
        1-compartment IV bolus has analytical solution:
        C(t) = (Dose/Vd) * exp(-ke * t)
        """
        dose = 1000  # mg
        vd = 50  # L
        ke = 0.1  # h^-1
        t = np.linspace(0, 48, 100)

        model = NCompartmentModel(n_compartments=1)
        c_computed = model.solve_iv_bolus(t, dose, vd, ke)

        # Analytical solution
        c_analytical = (dose / vd) * np.exp(-ke * t)

        # Should match very closely (within 1%)
        assert np.allclose(c_computed, c_analytical, rtol=0.01)

    def test_initial_concentration_equals_dose_over_vd(self):
        """At t=0, C(0) should equal Dose/Vd."""
        dose = 500  # mg
        vd = 25  # L
        expected_c0 = dose / vd  # 20 µg/mL

        model = NCompartmentModel(n_compartments=1)
        t = np.array([0])
        c = model.solve_iv_bolus(t, dose, vd, ke=0.1)

        assert np.isclose(c[0], expected_c0, rtol=0.01)

    def test_concentration_decreases_monotonically(self):
        """Concentration should decrease monotonically over time."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 100)
        c = model.solve_iv_bolus(t, dose=1000, vd=50, ke=0.1)

        # Check all differences are negative (monotonic decrease)
        diffs = np.diff(c)
        assert np.all(diffs <= 0)

    def test_ke_tlag_delays_elimination(self):
        """With ke_tlag, elimination should not start until ke_tlag."""
        dose = 1000
        vd = 50
        ke = 0.1
        ke_tlag = 5  # Elimination starts at 5 hours

        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 200)
        c_with_lag = model.solve_iv_bolus(t, dose, vd, ke, ke_tlag=ke_tlag)
        c_no_lag = model.solve_iv_bolus(t, dose, vd, ke, ke_tlag=0)

        # Before lag time, concentration with lag should be higher (no elimination yet)
        t_before_lag = t < (ke_tlag - 0.5)
        assert np.all(c_with_lag[t_before_lag] >= c_no_lag[t_before_lag])

        # After lag time, concentration with lag should still be higher
        t_after_lag = t > (ke_tlag + 1)
        assert np.all(c_with_lag[t_after_lag] >= c_no_lag[t_after_lag])


class TestTwoCompartmentIVBolus:
    """Test 2-compartment IV bolus behavior."""

    def test_two_compartment_shows_distribution_phase(self):
        """2-compartment should show initial rapid decrease (distribution)."""
        model = NCompartmentModel(n_compartments=2)
        t = np.linspace(0, 48, 200)

        # Default k12=1.5, k21=0.5 should show bimodal decay
        c = model.solve_iv_bolus(
            t, dose=1000, vd=50, ke=0.1,
            compartment_params={'k12': 1.5, 'k21': 0.5}
        )

        # First 5 hours should show steeper decline than last 20 hours
        # (distribution phase faster than elimination phase)
        early_slope = (c[10] - c[0]) / 10  # hours 0-2.4
        late_slope = (c[-1] - c[-50]) / ((t[-1] - t[-50]))  # last 20 hours

        assert abs(early_slope) > abs(late_slope)  # More negative = steeper


class TestOralAbsorption:
    """Test oral absorption models."""

    def test_oral_shows_absorption_phase(self):
        """Oral administration should show rise then fall (absorption then elimination)."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 200)

        c = model.solve_oral_absorption(
            t, dose=1000, vd=50, ke=0.1, ka=1.5, tlag=0
        )

        # Should show a peak (Tmax)
        cmax = np.max(c)
        assert cmax > 0
        tmax_idx = np.argmax(c)
        tmax = t[tmax_idx]

        # Should reach peak between 1 and 5 hours typically
        assert 0.5 < tmax < 8

        # Before peak: increasing concentration
        c_before_peak = c[:tmax_idx]
        diffs_before = np.diff(c_before_peak)
        assert np.sum(diffs_before > 0) > np.sum(diffs_before < 0)

        # After peak: decreasing concentration
        c_after_peak = c[tmax_idx:]
        diffs_after = np.diff(c_after_peak)
        assert np.sum(diffs_after < 0) > np.sum(diffs_after > 0)

    def test_oral_with_tlag_delays_absorption(self):
        """With lag time, absorption should be delayed."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 200)
        tlag = 3

        c_with_lag = model.solve_oral_absorption(
            t, dose=1000, vd=50, ke=0.1, ka=1.5, tlag=tlag
        )

        # Before lag time, concentration should be zero
        t_before_lag = t < tlag
        assert np.allclose(c_with_lag[t_before_lag], 0)

        # After lag time, concentration should be positive
        t_after_lag = t > tlag + 0.5
        assert np.any(c_with_lag[t_after_lag] > 0)

    def test_oral_concentration_scales_by_volume(self):
        """Oral concentration should be central amount divided by Vd."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 48, 200)

        c_low_vd = model.solve_oral_absorption(
            t, dose=1000, vd=50, ke=0.1, ka=1.5
        )
        c_high_vd = model.solve_oral_absorption(
            t, dose=1000, vd=100, ke=0.1, ka=1.5
        )

        assert np.isclose(np.max(c_low_vd) / np.max(c_high_vd), 2, rtol=0.05)

    def test_zero_order_absorption_is_supported(self):
        """Accepted zero-order absorption type should use a distinct input profile."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 24, 200)

        first_order = model.solve_oral_absorption(
            t, dose=1000, vd=50, ke=0.1, ka=1.5, absorption_type="first_order"
        )
        zero_order = model.solve_oral_absorption(
            t,
            dose=1000,
            vd=50,
            ke=0.1,
            absorption_type="zero_order",
            compartment_params={"zero_order_duration": 4},
        )

        assert np.max(zero_order) > 0
        assert not np.allclose(first_order, zero_order)

    def test_oral_more_than_three_compartments_returns_full_curve(self):
        """Generalized oral model should handle the schema's 1-10 compartment range."""
        model = NCompartmentModel(n_compartments=4)
        t = np.linspace(0, 24, 120)

        c = model.solve_oral_absorption(
            t, dose=1000, vd=50, ke=0.1, ka=1.5
        )

        assert len(c) == len(t)
        assert not np.any(np.isnan(c))


class TestPDModels:
    """Test pharmacodynamic models."""

    def test_direct_emax_at_zero_concentration(self):
        """At C=0, Direct Emax should equal E0."""
        c = np.array([0])
        effect = PDModel.direct_emax(c, emax=100, ec50=10, e0=0)
        assert np.isclose(effect[0], 0)

    def test_direct_emax_at_ec50(self):
        """At C=EC50, Direct Emax should equal E0 + Emax/2."""
        c = np.array([10])  # EC50
        effect = PDModel.direct_emax(c, emax=100, ec50=10, e0=0)
        assert np.isclose(effect[0], 50)  # E0 + Emax/2

    def test_direct_emax_at_high_concentration(self):
        """At very high C, Direct Emax should approach E0 + Emax."""
        c = np.array([1000])  # Very high
        effect = PDModel.direct_emax(c, emax=100, ec50=10, e0=0)
        assert np.isclose(effect[0], 100, rtol=0.01)

    def test_sigmoidal_emax_hill_coefficient_effect(self):
        """Hill coefficient should change sigmoidicity."""
        c = np.linspace(0, 50, 100)

        # Hill=1 (linear Emax)
        e1 = PDModel.sigmoidal_emax(c, emax=100, ec50=10, gamma=1)

        # Hill=2 (more sigmoidal)
        e2 = PDModel.sigmoidal_emax(c, emax=100, ec50=10, gamma=2)

        # Hill=0.5 (less sigmoidal)
        e05 = PDModel.sigmoidal_emax(c, emax=100, ec50=10, gamma=0.5)

        # Around EC50, Hill=2 should show steeper transition than Hill=1
        # This is a qualitative test - slope around EC50 should differ
        idx_around_ec50 = (c > 5) & (c < 15)
        slope1 = np.max(np.diff(e1[idx_around_ec50]))
        slope2 = np.max(np.diff(e2[idx_around_ec50]))
        slope05 = np.max(np.diff(e05[idx_around_ec50]))

        assert slope2 > slope1 > slope05

    def test_indirect_model_decreases_with_concentration(self):
        """Indirect model should decrease effect as concentration increases."""
        t = np.linspace(0, 24, 100)
        c_low = np.ones_like(t) * 1  # Constant low concentration
        c_high = np.ones_like(t) * 20  # Constant high concentration

        e_low = PDModel.indirect_model(t, c_low, emax=100, ec50=10, kin=0.1, kout=0.05, e0=100)
        e_high = PDModel.indirect_model(t, c_high, emax=100, ec50=10, kin=0.1, kout=0.05, e0=100)

        # Effect with high concentration should be lower
        assert np.mean(e_high) < np.mean(e_low)

    def test_dose_response_same_as_sigmoidal(self):
        """Dose-response should be identical to sigmoidal Emax."""
        c = np.linspace(0, 50, 100)
        e_sigmoid = PDModel.sigmoidal_emax(c, emax=100, ec50=10, gamma=2)
        e_dose = PDModel.dose_response(c, emax=100, ec50=10, gamma=2)

        assert np.allclose(e_sigmoid, e_dose)


class TestNumericalStability:
    """Test numerical stability of solvers."""

    def test_no_negative_concentrations(self):
        """Concentrations should never be negative."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 100, 1000)  # Long time with very small concentrations
        c = model.solve_iv_bolus(t, dose=1000, vd=50, ke=0.1)

        assert np.all(c >= 0)

    def test_no_nan_in_results(self):
        """Results should not contain NaN values."""
        model = NCompartmentModel(n_compartments=2)
        t = np.linspace(0, 48, 200)
        c = model.solve_iv_bolus(t, dose=1000, vd=50, ke=0.1)

        assert not np.any(np.isnan(c))

    def test_extreme_parameter_values(self):
        """Should handle extreme but realistic parameter values."""
        model = NCompartmentModel(n_compartments=1)
        t = np.linspace(0, 10, 100)

        # Very small ke (long half-life)
        c1 = model.solve_iv_bolus(t, dose=1000, vd=50, ke=0.001)
        assert not np.any(np.isnan(c1))

        # Very large ke (short half-life)
        c2 = model.solve_iv_bolus(t, dose=1000, vd=50, ke=10)
        assert not np.any(np.isnan(c2))

        # Very large Vd
        c3 = model.solve_iv_bolus(t, dose=1000, vd=10000, ke=0.1)
        assert not np.any(np.isnan(c3))
        assert c3[0] < 1  # Very dilute


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
