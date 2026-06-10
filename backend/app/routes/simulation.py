"""
Simulation-related API endpoints.
"""

from fastapi import APIRouter, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.schemas import (
    SimulationRequest,
    SimulationResponse,
    PopulationSimulationRequest,
    PopulationSimulationResponse,
    SensitivityAnalysisResponse,
    ParameterEstimationRequest,
    ParameterEstimationResponse,
    MetricsResponse,
)
from app.services.simulation import (
    execute_simulation,
    execute_population_simulation,
    execute_sensitivity_analysis,
    estimate_parameters,
)

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api", tags=["Simulation"])


@router.post("/simulate", response_model=SimulationResponse)
@limiter.limit("30/minute")
async def simulate(request: Request, sim_request: SimulationRequest):
    """
    Execute single PK/PD simulation with custom parameters.

    Returns:
        SimulationResponse with time, concentration, effect curves and metrics
    """
    try:
        result = execute_simulation(sim_request)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.post("/simulate/population", response_model=PopulationSimulationResponse)
@limiter.limit("5/minute")
async def population_simulation(request: Request, pop_request: PopulationSimulationRequest):
    """
    Execute Monte Carlo population simulation.

    Returns:
        PopulationSimulationResponse with percentile bands and PTA
    """
    try:
        result = execute_population_simulation(
            base_request=pop_request.base_request,
            n_simulations=pop_request.n_simulations,
            parameter_cv=pop_request.parameter_cv,
            therapeutic_min=pop_request.therapeutic_min,
            therapeutic_max=pop_request.therapeutic_max,
        )
        return PopulationSimulationResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Population simulation failed: {str(e)}"
        )


@router.post("/analyze/sensitivity", response_model=SensitivityAnalysisResponse)
@limiter.limit("10/minute")
async def sensitivity_analysis(request: Request, sens_request: SimulationRequest):
    """
    Perform one-way sensitivity analysis (tornado plot).

    Returns:
        SensitivityAnalysisResponse with sensitivity indices for each parameter
    """
    try:
        result = execute_sensitivity_analysis(sens_request)
        return SensitivityAnalysisResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Sensitivity analysis failed: {str(e)}"
        )


@router.post("/calculate/metrics", response_model=MetricsResponse)
async def calculate_metrics(params: dict):
    """
    Calculate real-time PK metrics without running full simulation.

    Quick calculation of: half-life, clearance, Vd, ke, ka, Tmax estimate
    """
    try:
        import numpy as np

        vd = params.get("vd", 50)
        cl = params.get("cl", 5)
        ke = params.get("ke", cl / vd if cl > 0 and vd > 0 else 0.1)
        ka = params.get("ka", 1.5)

        # Validate parameters
        if vd <= 0 or cl <= 0:
            raise ValueError("VD and CL must be positive")

        # Calculate metrics
        half_life = np.log(2) / ke if ke > 0 else np.inf
        tmax_estimate = 1 / (ka - ke) * np.log(ka / ke) if ka > ke > 0 else 0
        cl_vd_ratio = cl / vd
        bioavailability = params.get("bioavailability", 1.0)

        return MetricsResponse(
            half_life=float(half_life) if half_life != np.inf else 999999,
            clearance=float(cl),
            volume_of_distribution=float(vd),
            elimination_rate=float(ke),
            absorption_rate=float(ka),
            tmax_estimated=float(max(0, tmax_estimate)),
            cl_vd_ratio=float(cl_vd_ratio),
            bioavailability=float(bioavailability),
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Metrics calculation failed: {str(e)}")


@router.post("/estimate/parameters", response_model=ParameterEstimationResponse)
async def estimate_parameters_endpoint(request: ParameterEstimationRequest):
    """
    Estimate parameters from observed concentration-time data using L-BFGS-B optimization.

    Returns:
        ParameterEstimationResponse with estimated parameters and goodness-of-fit
    """
    try:
        result = estimate_parameters(
            observed_times=request.observed_times,
            observed_concentrations=request.observed_concentrations,
            initial_guess=request.initial_guess,
            route=request.route,
            compartments=request.compartments,
        )
        return ParameterEstimationResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Parameter estimation failed: {str(e)}"
        )
