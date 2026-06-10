"""
End-to-end integration tests for PKPD Simulator.
Tests complete workflows including simulations, population analysis, and parameter estimation.
"""

import pytest
import asyncio
from app.schemas import SimulationRequest, PopulationSimulationRequest
from app.services.simulation import execute_simulation, execute_population_simulation
from app.data.drugs_loader import load_drugs_database, get_drug


class TestEndToEnd:
    """End-to-end integration tests."""

    def test_complete_workflow(self):
        """Test complete simulation workflow with standard parameters."""
        # Create a standard simulation request
        request = SimulationRequest(
            dose=1000,
            route="IV",
            compartments=1,
            vd=50,
            cl=5,
            ka=1.5,
            duration=48,
            time_points=100,
            pd_model="emax",
            ec50=10,
            emax=100,
        )

        # Execute simulation
        response = execute_simulation(request)

        # Validate results
        assert response.cmax > 0
        assert response.half_life > 0
        assert response.auc > 0
        assert len(response.effect) == 100

    def test_drug_database_integrity(self):
        """Test that drug database is valid."""
        drugs = load_drugs_database()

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

        for drug_key, drug_data in drugs.items():
            for field in required_fields:
                assert field in drug_data, f"Drug {drug_key} missing field {field}"

            # Validate numeric ranges
            assert drug_data["vd"] > 0
            assert drug_data["cl"] > 0
            assert drug_data["therapeutic_min"] >= 0
            assert drug_data["therapeutic_max"] > drug_data["therapeutic_min"]
            assert drug_data["toxic_threshold"] > drug_data["therapeutic_max"]

    def test_multiple_drug_simulations(self):
        """Test simulations with different parameter combinations."""
        test_params = [
            {"vd": 50, "cl": 5, "route": "IV"},
            {"vd": 40, "cl": 8, "route": "Oral", "ka": 1.5},
            {"vd": 60, "cl": 3, "route": "IV"},
        ]
        
        for params in test_params:
            route = params.pop("route")
            ka = params.pop("ka", 1.5)
            request = SimulationRequest(
                dose=1000,
                route=route,
                compartments=1,
                ka=ka,
                duration=24,
                time_points=50,
                pd_model="emax",
                **params,
            )

            response = execute_simulation(request)
            assert response.cmax > 0

    def test_population_analysis_workflow(self):
        """Test complete population analysis workflow."""
        base_request = SimulationRequest(
            dose=1000,
            route="IV",
            compartments=1,
            vd=50,
            cl=5,
            duration=24,
            time_points=50,
        )

        pop_request = PopulationSimulationRequest(
            base_request=base_request,
            n_simulations=50,
            parameter_cv={"vd": 0.2, "cl": 0.3},
            therapeutic_min=10,
            therapeutic_max=30,
        )

        result = execute_population_simulation(
            base_request=pop_request.base_request,
            n_simulations=pop_request.n_simulations,
            parameter_cv=pop_request.parameter_cv,
            therapeutic_min=pop_request.therapeutic_min,
            therapeutic_max=pop_request.therapeutic_max,
        )

        assert 0 <= result["pta"] <= 100
        assert result["mean_cmax"] > 0

    def test_multi_compartment_workflow(self):
        """Test workflow with multi-compartment models."""
        for compartments in [1, 2, 3]:
            request = SimulationRequest(
                dose=1000,
                route="IV",
                compartments=compartments,
                vd=50,
                cl=5,
                duration=24,
                time_points=50,
            )

            response = execute_simulation(request)
            assert response.cmax > 0
            assert response.half_life > 0

    def test_multiple_absorption_types(self):
        """Test different absorption models."""
        absorption_types = ["first_order", "zero_order", "transit"]

        for absorption_type in absorption_types:
            request = SimulationRequest(
                dose=1000,
                route="Oral",
                compartments=1,
                vd=50,
                cl=5,
                ka=1.5,
                duration=24,
                time_points=50,
                absorption_type=absorption_type,
            )

            response = execute_simulation(request)
            assert response.cmax > 0
            assert len(response.effect) == 50

    def test_all_pd_models(self):
        """Test all PD models."""
        pd_models = ["none", "emax", "sigmoidal", "indirect", "dose_response"]

        for pd_model in pd_models:
            request = SimulationRequest(
                dose=1000,
                route="IV",
                compartments=1,
                vd=50,
                cl=5,
                ka=1.5,
                duration=24,
                time_points=50,
                pd_model=pd_model,
                emax=100,
                ec50=10,
                gamma=1,
            )

            response = execute_simulation(request)
            assert len(response.effect) == 50
            assert all(isinstance(e, float) for e in response.effect)

    def test_parameter_ranges(self):
        """Test simulations with different parameter ranges."""
        test_cases = [
            {"vd": 0.5, "cl": 0.05, "dose": 100, "duration": 24},
            {"vd": 100, "cl": 50, "dose": 5000, "duration": 24},
            {"vd": 50, "cl": 5, "duration": 48, "dose": 1000},
            {"vd": 50, "cl": 5, "duration": 72, "dose": 1000},
        ]

        for params in test_cases:
            request = SimulationRequest(
                dose=params.get("dose", 1000),
                route="IV",
                compartments=1,
                vd=params.get("vd", 50),
                cl=params.get("cl", 5),
                ka=1.5,
                duration=params.get("duration", 24),
                time_points=50,
                post_duration_hours=12,  # Explicitly set to avoid validation error
            )

            response = execute_simulation(request)
            assert response.cmax >= 0
            assert response.auc >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
