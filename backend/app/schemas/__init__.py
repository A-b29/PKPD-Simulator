"""
Pydantic request/response models for API endpoints.
All models use Pydantic v2 syntax with proper field validators.
"""

from typing import List, Dict, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class SimulationRequest(BaseModel):
    """Request model for single simulation endpoint."""

    # Compartment parameters
    dose: float = Field(..., gt=0, description="Dose amount (mg)")
    route: str = Field("IV", description="Route of administration: 'IV' or 'Oral'")
    compartments: int = Field(1, ge=1, le=10, description="Number of compartments (1-10)")

    # PK parameters (customizable)
    vd: float = Field(..., gt=0, description="Volume of distribution (L)")
    cl: float = Field(..., gt=0, description="Clearance (L/h)")
    ke: float = Field(0.0, ge=0, description="Elimination rate constant (h⁻¹), auto-calculated if 0")
    ke_tlag: float = Field(0, ge=0, description="Lag time before elimination starts (h)")
    ka: float = Field(1.5, ge=0, description="Absorption rate constant (h⁻¹)")
    tlag: float = Field(0, ge=0, description="Absorption lag time (h)")

    # Multi-compartment parameters
    compartment_params: Dict = Field(
        default_factory=dict,
        description="Inter-compartmental rate constants: {k12, k21, k13, k31, ...}"
    )

    # Absorption options
    absorption_type: str = Field(
        "first_order",
        description="Absorption model: 'first_order', 'zero_order', or 'transit'"
    )
    n_transit: int = Field(4, ge=1, description="Number of transit compartments for transit model")

    # Harmonics for parameters (time-varying modulation)
    ka_harmonic: bool = Field(False, description="Enable harmonic modulation of ka")
    ka_harmonic_amplitude: float = Field(0.1, ge=0, le=1, description="Amplitude of ka harmonics")
    ka_harmonic_frequency: float = Field(0.1, gt=0, description="Frequency of ka harmonics (cycles/h)")

    ke_harmonic: bool = Field(False, description="Enable harmonic modulation of ke")
    ke_harmonic_amplitude: float = Field(0.1, ge=0, le=1, description="Amplitude of ke harmonics")
    ke_harmonic_frequency: float = Field(0.1, gt=0, description="Frequency of ke harmonics (cycles/h)")

    # Simulation parameters
    duration: float = Field(48, gt=0, description="Simulation duration (h)")
    time_points: int = Field(500, ge=10, le=5000, description="Number of time points")
    post_duration_hours: float = Field(
        24, gt=0, description="Calculate concentration at this time point (h)"
    )

    # PD parameters (optional)
    pd_model: str = Field(
        "none",
        description="PD model: 'none', 'emax', 'sigmoidal', 'indirect', or 'dose_response'"
    )
    emax: float = Field(100, description="Maximum effect")
    ec50: float = Field(10, gt=0, description="Concentration at 50% effect (µg/mL)")
    gamma: float = Field(1, gt=0, description="Hill coefficient (sigmoidicity)")
    e0: float = Field(0, description="Baseline effect")
    kin: float = Field(0.1, gt=0, description="Synthesis rate for indirect model (h⁻¹)")
    kout: float = Field(0.05, gt=0, description="Elimination rate for indirect model (h⁻¹)")

    @field_validator("route")
    @classmethod
    def validate_route(cls, v: str) -> str:
        """Validate route is either IV or Oral."""
        if v.upper() not in ["IV", "ORAL"]:
            raise ValueError("Route must be 'IV' or 'Oral'")
        return v.upper()

    @field_validator("absorption_type")
    @classmethod
    def validate_absorption_type(cls, v: str) -> str:
        """Validate absorption type."""
        valid_types = ["first_order", "zero_order", "transit"]
        if v.lower() not in valid_types:
            raise ValueError(f"Absorption type must be one of {valid_types}")
        return v.lower()

    @field_validator("pd_model")
    @classmethod
    def validate_pd_model(cls, v: str) -> str:
        """Validate PD model."""
        valid_models = ["none", "emax", "sigmoidal", "indirect", "dose_response"]
        if v.lower() not in valid_models:
            raise ValueError(f"PD model must be one of {valid_models}")
        return v.lower()

    @model_validator(mode="after")
    def validate_post_duration(self):
        """Ensure post_duration_hours <= duration."""
        if self.post_duration_hours > self.duration:
            raise ValueError("post_duration_hours must be <= duration")
        return self


class SimulationResponse(BaseModel):
    """Response model for simulation endpoint."""

    time: List[float] = Field(..., description="Time points (h)")
    concentration: List[float] = Field(..., description="Central compartment concentration (µg/mL)")
    effect: List[float] = Field(..., description="Pharmacodynamic effect")
    cmax: float = Field(..., description="Maximum concentration (µg/mL)")
    tmax: float = Field(..., description="Time of maximum concentration (h)")
    auc: float = Field(..., description="Area under the curve (µg·h/mL)")
    half_life: float = Field(..., description="Elimination half-life (h)")
    concentration_at_duration: float = Field(
        ..., description="Concentration at simulation end time (µg/mL)"
    )
    post_duration_concentration: float = Field(
        ..., description="Concentration at post_duration_hours (µg/mL)"
    )


class PopulationSimulationRequest(BaseModel):
    """Request model for Monte Carlo population simulation."""

    base_request: SimulationRequest = Field(..., description="Base simulation parameters")
    n_simulations: int = Field(
        1000, ge=1, le=10000, description="Number of Monte Carlo simulations"
    )
    parameter_cv: Dict[str, float] = Field(
        default_factory=dict,
        description="Coefficient of variation for parameters (e.g., {'vd': 0.25, 'cl': 0.30})"
    )
    therapeutic_min: float = Field(0, ge=0, description="Lower therapeutic concentration (µg/mL)")
    therapeutic_max: float = Field(100, gt=0, description="Upper therapeutic concentration (µg/mL)")

    @model_validator(mode="after")
    def validate_therapeutic_range(self):
        """Ensure therapeutic_min < therapeutic_max."""
        if self.therapeutic_min >= self.therapeutic_max:
            raise ValueError("therapeutic_min must be < therapeutic_max")
        return self


class PopulationSimulationResponse(BaseModel):
    """Response model for population simulation endpoint."""

    mean_concentration: List[float] = Field(..., description="Mean concentration at each time")
    median_concentration: List[float] = Field(..., description="Median concentration")
    p5_concentration: List[float] = Field(..., description="5th percentile")
    p25_concentration: List[float] = Field(..., description="25th percentile")
    p75_concentration: List[float] = Field(..., description="75th percentile")
    p95_concentration: List[float] = Field(..., description="95th percentile")
    time: List[float] = Field(..., description="Time points (h)")
    individual_simulations: List[List[float]] = Field(
        ..., description="Sample of individual simulations"
    )
    pta: float = Field(..., ge=0, le=100, description="Probability of target attainment (%)")
    mean_cmax: float = Field(..., description="Mean maximum concentration (µg/mL)")
    mean_auc: float = Field(..., description="Mean AUC (µg·h/mL)")
    mean_half_life: float = Field(..., description="Mean half-life (h)")


class SensitivityAnalysisResponse(BaseModel):
    """Response model for sensitivity analysis endpoint."""

    parameters: List[str] = Field(..., description="Parameter names analyzed")
    cmax_sensitivity: List[float] = Field(
        ..., description="% change in Cmax per % change in parameter"
    )
    auc_sensitivity: List[float] = Field(..., description="% change in AUC per % change in parameter")
    tmax_sensitivity: List[float] = Field(
        ..., description="% change in Tmax per % change in parameter"
    )


class ParameterEstimationRequest(BaseModel):
    """Request model for parameter estimation endpoint."""

    observed_times: List[float] = Field(..., description="Times of observations (h)")
    observed_concentrations: List[float] = Field(
        ..., description="Observed concentrations (µg/mL)"
    )
    initial_guess: Dict[str, float] = Field(
        ..., description="Initial parameter guesses (e.g., vd, cl, ke, ka)"
    )
    route: str = Field("IV", description="Route of administration")
    compartments: int = Field(1, ge=1, le=10, description="Number of compartments")

    @field_validator("route")
    @classmethod
    def validate_route(cls, v: str) -> str:
        """Validate route."""
        if v.upper() not in ["IV", "ORAL"]:
            raise ValueError("Route must be 'IV' or 'Oral'")
        return v.upper()

    @model_validator(mode="after")
    def validate_times_and_concentrations(self):
        """Ensure times and concentrations have same length."""
        if len(self.observed_times) != len(self.observed_concentrations):
            raise ValueError("observed_times and observed_concentrations must have same length")
        return self


class ParameterEstimationResponse(BaseModel):
    """Response model for parameter estimation endpoint."""

    estimated_params: Dict[str, float] = Field(..., description="Estimated parameter values")
    predicted_concentration: List[float] = Field(
        ..., description="Model-predicted concentrations"
    )
    time: List[float] = Field(..., description="Time points (h)")
    rmse: float = Field(..., ge=0, description="Root mean squared error")
    r_squared: float = Field(..., le=1, description="Coefficient of determination (R²)")


class DrugData(BaseModel):
    """Model for drug information."""

    name: str = Field(..., description="Drug name")
    category: str = Field(..., description="Therapeutic category")
    vd: float = Field(..., gt=0, description="Volume of distribution (L)")
    cl: float = Field(..., gt=0, description="Clearance (L/h)")
    ka: float = Field(1.5, ge=0, description="Absorption rate constant (h⁻¹)")
    route: str = Field("IV", description="Primary route of administration")
    therapeutic_min: float = Field(0, ge=0, description="Minimum therapeutic concentration")
    therapeutic_max: float = Field(100, gt=0, description="Maximum therapeutic concentration")
    toxic_threshold: float = Field(200, gt=0, description="Toxic concentration threshold")
    dosing_interval: float = Field(12, gt=0, description="Recommended dosing interval (h)")
    adverse_effects: str = Field("", description="Known adverse effects")
    compartments: int = Field(1, ge=1, le=10, description="Number of compartments")


class MetricsResponse(BaseModel):
    """Response model for real-time metrics calculation."""

    half_life: float = Field(..., description="Elimination half-life (h)")
    clearance: float = Field(..., description="Clearance (L/h)")
    volume_of_distribution: float = Field(..., description="Volume of distribution (L)")
    elimination_rate: float = Field(..., description="Elimination rate constant (h⁻¹)")
    absorption_rate: float = Field(..., description="Absorption rate constant (h⁻¹)")
    tmax_estimated: float = Field(..., description="Estimated time of maximum concentration (h)")
    cl_vd_ratio: float = Field(..., description="CL/Vd ratio (should equal ke)")
    bioavailability: float = Field(..., ge=0, le=1, description="Relative bioavailability (0-1)")


# ==================== UTILITY FUNCTIONS ====================


def validate_simulation_request(request: SimulationRequest) -> None:
    """Validate a simulation request comprehensively."""
    if request.dose <= 0:
        raise ValueError("Dose must be positive")
    if request.vd <= 0:
        raise ValueError("Vd must be positive")
    if request.cl <= 0:
        raise ValueError("Clearance must be positive")
    if request.duration <= 0:
        raise ValueError("Duration must be positive")
    if request.time_points < 10:
        raise ValueError("At least 10 time points required")
