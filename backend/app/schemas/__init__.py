"""
Pydantic request/response models for API endpoints.
All models use Pydantic v2 syntax with proper field validators.
"""

from datetime import datetime
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class PatientCovariates(BaseModel):
    """
    Patient covariates for individualized (covariate-adjusted) dosing.

    When attached to a simulation, these scale the population Vd/CL using
    standard allometric (weight) and renal-function (CrCl) relationships.
    """

    weight: float = Field(70.0, gt=0, le=500, description="Body weight (kg)")
    age: float = Field(40.0, ge=0, le=120, description="Age (years)")
    sex: str = Field("male", description="Biological sex: 'male' or 'female'")
    serum_creatinine: Optional[float] = Field(
        None, gt=0, le=20, description="Serum creatinine (mg/dL); used to estimate CrCl"
    )
    crcl: Optional[float] = Field(
        None, gt=0, le=250, description="Creatinine clearance (mL/min); overrides estimate if given"
    )
    renal_fraction: float = Field(
        0.0,
        ge=0,
        le=1,
        description="Fraction of clearance that is renal (0=fully hepatic, 1=fully renal)",
    )

    @field_validator("sex")
    @classmethod
    def validate_sex(cls, v: str) -> str:
        """Validate biological sex used by the Cockcroft-Gault estimate."""
        if v.lower() not in ["male", "female"]:
            raise ValueError("sex must be 'male' or 'female'")
        return v.lower()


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

    # Nonlinear (Michaelis-Menten) elimination — e.g. Phenytoin
    elimination_model: str = Field(
        "linear",
        description="Elimination kinetics: 'linear' (first-order) or 'michaelis_menten' (saturable)",
    )
    vmax: float = Field(
        0.0, ge=0, description="Maximum elimination rate for MM kinetics (µg/mL/h)"
    )
    km: float = Field(
        0.0, ge=0, description="Michaelis constant for MM kinetics (µg/mL)"
    )

    # Multiple dosing / steady-state
    n_doses: int = Field(1, ge=1, le=100, description="Number of repeated doses")
    dosing_interval: float = Field(
        24, gt=0, description="Interval between repeated doses (h)"
    )

    # Patient covariates (optional) — scales Vd/CL when provided
    covariates: Optional["PatientCovariates"] = Field(
        None, description="Patient covariates (weight, age, CrCl) for individualized dosing"
    )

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

    @field_validator("elimination_model")
    @classmethod
    def validate_elimination_model(cls, v: str) -> str:
        """Validate elimination kinetics type."""
        valid = ["linear", "michaelis_menten"]
        if v.lower() not in valid:
            raise ValueError(f"elimination_model must be one of {valid}")
        return v.lower()

    @model_validator(mode="after")
    def validate_post_duration(self):
        """Ensure post_duration_hours <= duration."""
        if self.post_duration_hours > self.duration:
            raise ValueError("post_duration_hours must be <= duration")
        return self

    @model_validator(mode="after")
    def validate_michaelis_menten(self):
        """Require positive Vmax and Km when MM elimination is selected."""
        if self.elimination_model == "michaelis_menten":
            if self.vmax <= 0:
                raise ValueError("vmax must be > 0 for michaelis_menten elimination")
            if self.km <= 0:
                raise ValueError("km must be > 0 for michaelis_menten elimination")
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

    # Multi-dose / steady-state metrics (populated only when n_doses > 1)
    is_multidose: bool = Field(False, description="Whether this was a multiple-dose simulation")
    css_max: Optional[float] = Field(
        None, description="Peak concentration during the last dosing interval (µg/mL)"
    )
    css_min: Optional[float] = Field(
        None, description="Trough concentration during the last dosing interval (µg/mL)"
    )
    css_avg: Optional[float] = Field(
        None, description="Average concentration over the last dosing interval (µg/mL)"
    )
    accumulation_ratio: Optional[float] = Field(
        None, description="Steady-state accumulation ratio (linear kinetics)"
    )
    steady_state_reached: Optional[bool] = Field(
        None, description="Whether ~5 half-lives elapsed within the simulation window"
    )

    # Covariate adjustment audit (populated only when covariates are supplied)
    adjusted_vd: Optional[float] = Field(
        None, description="Covariate-adjusted volume of distribution (L)"
    )
    adjusted_cl: Optional[float] = Field(
        None, description="Covariate-adjusted clearance (L/h)"
    )
    estimated_crcl: Optional[float] = Field(
        None, description="Cockcroft-Gault estimated creatinine clearance (mL/min)"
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


class SaveSimulationRequest(BaseModel):
    """Request to persist a simulation to history."""

    label: str = Field("", max_length=255, description="User label for the saved run")
    drug_name: str = Field("", max_length=255, description="Associated drug name")
    parameters: Dict = Field(..., description="Simulation request parameters")
    results: Dict = Field(..., description="Simulation results to store")


class SimulationRecordSummary(BaseModel):
    """Lightweight saved-simulation summary for list views."""

    id: int
    label: str
    drug_name: str
    cmax: Optional[float] = None
    auc: Optional[float] = None
    half_life: Optional[float] = None
    created_at: datetime


class SimulationRecordDetail(SimulationRecordSummary):
    """Full saved simulation including stored parameters and results."""

    parameters: Dict
    results: Dict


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


class CovariateAdjustmentRequest(BaseModel):
    """Request to preview covariate-adjusted PK parameters."""

    vd: float = Field(..., gt=0, description="Population volume of distribution (L)")
    cl: float = Field(..., gt=0, description="Population clearance (L/h)")
    covariates: PatientCovariates = Field(..., description="Patient covariates")


class CovariateAdjustmentResponse(BaseModel):
    """Covariate-adjusted PK parameters with before/after comparison."""

    original_vd: float = Field(..., description="Population Vd (L)")
    original_cl: float = Field(..., description="Population CL (L/h)")
    adjusted_vd: float = Field(..., description="Covariate-adjusted Vd (L)")
    adjusted_cl: float = Field(..., description="Covariate-adjusted CL (L/h)")
    estimated_crcl: Optional[float] = Field(
        None, description="Effective creatinine clearance used (mL/min)"
    )
    original_half_life: float = Field(..., description="Half-life with population params (h)")
    adjusted_half_life: float = Field(..., description="Half-life with adjusted params (h)")


class DrugInteraction(BaseModel):
    """A single drug-drug interaction record."""

    drug_a: str = Field(..., description="First drug (database key)")
    drug_b: str = Field(..., description="Second drug (database key)")
    severity: str = Field(..., description="Severity: 'major', 'moderate', or 'minor'")
    mechanism: str = Field("", description="Pharmacologic mechanism of the interaction")
    effect: str = Field("", description="Clinical consequence")
    management: str = Field("", description="Recommended management")


class InteractionCheckRequest(BaseModel):
    """Request to screen a list of co-prescribed drugs for interactions."""

    drugs: List[str] = Field(
        ..., min_length=1, description="List of drug names/keys to screen together"
    )


class InteractionCheckResponse(BaseModel):
    """Result of screening a drug list for interactions."""

    interactions: List[DrugInteraction] = Field(
        ..., description="Interactions found among the supplied drugs"
    )
    count: int = Field(..., ge=0, description="Number of interactions found")
    highest_severity: Optional[str] = Field(
        None, description="Most severe interaction found, if any"
    )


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
