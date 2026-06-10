"""
Integration tests for API endpoints.
Tests the complete simulation pipeline and all endpoints.
"""

import pytest
import numpy as np
from app.schemas import (
    SimulationRequest,
    PopulationSimulationRequest,
    ParameterEstimationRequest,
)
from app.services.simulation import (
    execute_simulation,
    execute_population_simulation,
    execute_sensitivity_analysis,
    estimate_parameters,
)


@pytest.fixture
def base_simulation_request():
    """Base simulation request for testing."""
    return SimulationRequest(
        dose=1000,
        route="IV",
        compartments=1,
        vd=50,
        cl=5,
        ke=0,
        duration=48,
        time_points=100,
        pd_model="emax",
        emax=100,
        ec50=10,
    )


class TestSimulationEndpoint:
    """Test single simulation endpoint."""

    def test_iv_bolus_simulation(self, base_simulation_request):
        """Test IV bolus simulation."""
        response = execute_simulation(base_simulation_request)

        assert len(response.time) == 100
        assert len(response.concentration) == 100
        assert len(response.effect) == 100
        assert response.cmax > 0
        assert response.tmax >= 0
        assert response.auc > 0
        assert response.half_life > 0

    def test_oral_absorption_simulation(self, base_simulation_request):
        """Test oral absorption simulation."""
        request = base_simulation_request.model_copy(update={"route": "Oral", "ka": 1.5})
        response = execute_simulation(request)

        assert len(response.time) == 100
        assert len(response.concentration) == 100
        assert response.cmax > 0
        # For oral, Tmax should be > 0 (absorption phase)
        assert response.tmax > 0

    def test_multi_compartment_simulation(self, base_simulation_request):
        """Test 2-compartment simulation."""
        request = base_simulation_request.model_copy(update={"compartments": 2})
        response = execute_simulation(request)

        assert len(response.concentration) == 100
        assert response.cmax > 0

    def test_pd_model_none(self, base_simulation_request):
        """Test that pd_model='none' returns zero effect."""
        request = base_simulation_request.model_copy(update={"pd_model": "none"})
        response = execute_simulation(request)

        assert np.allclose(response.effect, 0)

    def test_pd_model_emax(self, base_simulation_request):
        """Test direct Emax PD model."""
        response = execute_simulation(base_simulation_request)

        # Effect should increase with concentration
        assert response.effect[0] >= 0
        assert all(e >= 0 for e in response.effect)

    def test_sigmoidal_emax(self, base_simulation_request):
        """Test sigmoidal Emax PD model."""
        request = base_simulation_request.model_copy(update={"pd_model": "sigmoidal", "gamma": 2})
        response = execute_simulation(request)

        assert len(response.effect) == 100
        assert all(e >= 0 for e in response.effect)

    def test_lag_time(self, base_simulation_request):
        """Test absorption lag time."""
        request = base_simulation_request.model_copy(
            update={"route": "Oral", "tlag": 2, "duration": 48}
        )
        response = execute_simulation(request)

        # Check that concentration is zero during lag time
        lag_idx = int(2 * 100 / 48)  # Approximate index for 2 hours
        assert response.concentration[lag_idx] < 0.1  # Should be near zero


class TestPopulationSimulation:
    """Test population simulation endpoint."""

    def test_population_simulation_basic(self, base_simulation_request):
        """Test basic population simulation."""
        request = PopulationSimulationRequest(
            base_request=base_simulation_request,
            n_simulations=100,
            parameter_cv={"vd": 0.2, "cl": 0.2},
        )

        result = execute_population_simulation(
            base_request=request.base_request,
            n_simulations=request.n_simulations,
            parameter_cv=request.parameter_cv,
        )

        assert len(result["mean_concentration"]) == 100
        assert len(result["median_concentration"]) == 100
        assert len(result["p5_concentration"]) == 100
        assert len(result["p95_concentration"]) == 100
        assert 0 <= result["pta"] <= 100
        assert result["mean_cmax"] > 0
        assert result["mean_auc"] > 0

    def test_population_percentiles(self, base_simulation_request):
        """Test that percentiles are properly ordered."""
        request = PopulationSimulationRequest(
            base_request=base_simulation_request,
            n_simulations=200,
            parameter_cv={"vd": 0.3, "cl": 0.3},
        )

        result = execute_population_simulation(
            base_request=request.base_request,
            n_simulations=request.n_simulations,
            parameter_cv=request.parameter_cv,
        )

        # At each time point, percentiles should be ordered
        for i in range(len(result["time"])):
            p5 = result["p5_concentration"][i]
            p25 = result["p25_concentration"][i]
            p50 = result["median_concentration"][i]
            p75 = result["p75_concentration"][i]
            p95 = result["p95_concentration"][i]

            assert p5 <= p25 <= p50 <= p75 <= p95

    def test_pta_calculation(self, base_simulation_request):
        """Test probability of target attainment."""
        request = PopulationSimulationRequest(
            base_request=base_simulation_request,
            n_simulations=100,
            therapeutic_min=15,
            therapeutic_max=25,
        )

        result = execute_population_simulation(
            base_request=request.base_request,
            n_simulations=request.n_simulations,
            therapeutic_min=request.therapeutic_min,
            therapeutic_max=request.therapeutic_max,
        )

        # PTA should be between 0-100
        assert 0 <= result["pta"] <= 100


class TestSensitivityAnalysis:
    """Test sensitivity analysis endpoint."""

    def test_sensitivity_analysis_structure(self, base_simulation_request):
        """Test sensitivity analysis returns proper structure."""
        result = execute_sensitivity_analysis(base_simulation_request)

        assert "parameters" in result
        assert "cmax_sensitivity" in result
        assert "auc_sensitivity" in result
        assert "tmax_sensitivity" in result

        assert len(result["parameters"]) > 0
        assert len(result["cmax_sensitivity"]) == len(result["parameters"])

    def test_sensitivity_values(self, base_simulation_request):
        """Test that sensitivity values are reasonable."""
        result = execute_sensitivity_analysis(base_simulation_request)

        # Sensitivities should be numeric
        for sens in result["cmax_sensitivity"]:
            assert isinstance(sens, (int, float))

        for sens in result["auc_sensitivity"]:
            assert isinstance(sens, (int, float))


class TestParameterEstimation:
    """Test parameter estimation endpoint."""

    def test_parameter_estimation_basic(self, base_simulation_request):
        """Test basic parameter estimation."""
        # First simulate to get "observed" data
        response = execute_simulation(base_simulation_request)
        observed_times = np.linspace(0, 48, 20).tolist()
        observed_conc = np.interp(
            observed_times, response.time, response.concentration
        ).tolist()

        result = estimate_parameters(
            observed_times=observed_times,
            observed_concentrations=observed_conc,
            initial_guess={"vd": 45, "cl": 4.5, "ka": 1.5},
            route="IV",
            compartments=1,
        )

        assert "estimated_params" in result
        assert "predicted_concentration" in result
        assert "rmse" in result
        assert "r_squared" in result

        # R-squared should be reasonable for fitting to same model
        assert result["r_squared"] >= 0.9

    def test_parameter_estimation_metrics(self):
        """Test parameter estimation goodness-of-fit metrics."""
        # Simple synthetic data
        observed_times = [0, 1, 2, 4, 8, 12, 24]
        observed_conc = [20, 15, 12, 8, 3, 1, 0.1]

        result = estimate_parameters(
            observed_times=observed_times,
            observed_concentrations=observed_conc,
            initial_guess={"vd": 50, "cl": 5, "ka": 1.5},
            route="IV",
            compartments=1,
        )

        # Should have valid metrics
        assert result["rmse"] >= 0
        assert 0 <= result["r_squared"] <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
