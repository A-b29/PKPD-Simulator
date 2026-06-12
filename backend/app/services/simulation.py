"""
Simulation service - core business logic for PK/PD calculations.
Separates mathematical computation from API concerns.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy.integrate import trapezoid
from scipy.optimize import minimize

from app.models.pk_models import NCompartmentModel, PDModel
from app.schemas import SimulationRequest, SimulationResponse
from app.services.covariates import apply_covariates


def calculate_metrics(concentration: np.ndarray, time: np.ndarray) -> Dict:
    """
    Calculate key pharmacokinetic metrics from concentration-time data.

    Args:
        concentration: Concentration array
        time: Time array

    Returns:
        Dictionary with: cmax, tmax, auc, half_life, elimination_rate
    """
    # Cmax and Tmax
    cmax = np.max(concentration)
    tmax = time[np.argmax(concentration)]

    # AUC using trapezoidal rule
    auc = float(trapezoid(concentration, time))

    # Elimination phase (last 3 time points)
    if len(concentration) > 3:
        t_elim = time[-3:]
        c_elim = concentration[-3:]
        # Log-linear regression for elimination rate
        valid_idx = c_elim > 0
        if np.sum(valid_idx) >= 2:
            log_c = np.log(c_elim[valid_idx])
            t_valid = t_elim[valid_idx]
            # Linear fit: ln(C) = ln(C0) - ke*t
            coeffs = np.polyfit(t_valid, log_c, 1)
            ke = -coeffs[0]
            half_life = np.log(2) / ke if ke > 0 else np.inf
        else:
            half_life = np.inf
            ke = 0
    else:
        half_life = np.inf
        ke = 0

    return {
        "cmax": float(cmax),
        "tmax": float(tmax),
        "auc": float(auc),
        "half_life": float(half_life),
        "elimination_rate": float(ke),
    }


def execute_simulation(request: SimulationRequest) -> SimulationResponse:
    """
    Execute a single PK/PD simulation.

    Args:
        request: SimulationRequest with all parameters

    Returns:
        SimulationResponse with results
    """
    # Time vector for simulation
    t = np.linspace(0, request.duration, request.time_points)

    # Initialize model
    model = NCompartmentModel(request.compartments)

    # Apply patient covariates (allometric + renal scaling) when supplied.
    vd, cl = request.vd, request.cl
    adjusted_vd = adjusted_cl = estimated_crcl = None
    if request.covariates is not None:
        vd, cl, cov_info = apply_covariates(request.vd, request.cl, request.covariates)
        adjusted_vd, adjusted_cl = vd, cl
        estimated_crcl = cov_info.get("crcl")

    # Use provided ke if available, otherwise calculate from cl/vd
    effective_ke = request.ke if request.ke > 0 else (cl / vd)

    # Set compartment parameters defaults if not provided
    compartment_params = request.compartment_params or {}
    if not compartment_params:
        if request.compartments == 2:
            compartment_params = {"k12": 1.5, "k21": 0.5}
        elif request.compartments == 3:
            compartment_params = {"k12": 1.5, "k21": 0.5, "k13": 0.8, "k31": 0.3}
    compartment_params["n_transit"] = request.n_transit

    # Calculate plasma concentration (single- or multiple-dose)
    c = _compute_concentration(request, t, vd, effective_ke, compartment_params)

    # Calculate effect
    effect = calculate_effect(
        c,
        request.pd_model,
        t,
        request.emax,
        request.ec50,
        request.gamma,
        request.e0,
        request.kin,
        request.kout,
    )

    # Calculate metrics
    metrics = calculate_metrics(c, t)

    # Find concentration at specified post_duration_hours
    post_duration_concentration = float(
        np.interp(request.post_duration_hours, t, c)
    )

    # Find concentration at end of duration
    concentration_at_duration = float(c[-1])

    # Steady-state metrics for multiple dosing
    ss = (
        _steady_state_metrics(c, t, request, effective_ke)
        if request.n_doses > 1
        else {}
    )

    return SimulationResponse(
        time=t.tolist(),
        concentration=c.tolist(),
        effect=effect.tolist(),
        cmax=metrics["cmax"],
        tmax=metrics["tmax"],
        auc=metrics["auc"],
        half_life=metrics["half_life"],
        concentration_at_duration=concentration_at_duration,
        post_duration_concentration=post_duration_concentration,
        is_multidose=request.n_doses > 1,
        css_max=ss.get("css_max"),
        css_min=ss.get("css_min"),
        css_avg=ss.get("css_avg"),
        accumulation_ratio=ss.get("accumulation_ratio"),
        steady_state_reached=ss.get("steady_state_reached"),
        adjusted_vd=adjusted_vd,
        adjusted_cl=adjusted_cl,
        estimated_crcl=estimated_crcl,
    )


def _compute_concentration(
    request: SimulationRequest,
    t: np.ndarray,
    vd: float,
    effective_ke: float,
    compartment_params: Dict,
) -> np.ndarray:
    """
    Compute the central-compartment concentration curve for a request,
    dispatching between single-dose, multi-dose (superposition) and
    nonlinear/multi-dose (event-based) solvers.
    """
    model = NCompartmentModel(request.compartments)
    is_mm = request.elimination_model == "michaelis_menten"

    # --- Single dose -----------------------------------------------------
    if request.n_doses <= 1:
        return _single_dose_curve(model, request, t, vd, effective_ke, compartment_params)

    # --- Multiple doses --------------------------------------------------
    one_compartment = request.compartments == 1
    first_order_oral = request.route == "Oral" and request.absorption_type == "first_order"

    # Event-based engine is required for nonlinear (MM) kinetics and is also
    # exact for the linear 1-compartment IV / first-order oral cases.
    if one_compartment and (request.route == "IV" or first_order_oral):
        return model.solve_multidose_1c(
            t,
            request.dose,
            vd,
            effective_ke,
            route=request.route,
            ka=request.ka,
            tlag=request.tlag,
            n_doses=request.n_doses,
            dosing_interval=request.dosing_interval,
            elimination_model=request.elimination_model,
            vmax=request.vmax,
            km=request.km,
        )

    if is_mm:
        raise ValueError(
            "Michaelis-Menten multiple dosing is supported only for "
            "1-compartment IV or first-order oral models."
        )

    # Linear superposition for the remaining (multi-compartment / transit /
    # zero-order) models — valid because linear PK obeys superposition.
    single = _single_dose_curve(model, request, t, vd, effective_ke, compartment_params)
    total = np.zeros_like(t)
    for i in range(request.n_doses):
        shift = i * request.dosing_interval
        if shift > t[-1]:
            break
        contribution = np.interp(t - shift, t, single, left=0.0, right=single[-1])
        total += np.where(t >= shift, contribution, 0.0)
    return total


def _single_dose_curve(
    model: NCompartmentModel,
    request: SimulationRequest,
    t: np.ndarray,
    vd: float,
    effective_ke: float,
    compartment_params: Dict,
) -> np.ndarray:
    """Single-dose concentration curve for the configured route/absorption."""
    if request.route == "IV":
        return model.solve_iv_bolus(
            t,
            request.dose,
            vd,
            effective_ke,
            compartment_params,
            request.ke_tlag,
            request.ke_harmonic,
            request.ke_harmonic_amplitude,
            request.ke_harmonic_frequency,
            request.elimination_model,
            request.vmax,
            request.km,
        )
    return model.solve_oral_absorption(
        t,
        request.dose,
        vd,
        effective_ke,
        request.ka,
        request.tlag,
        compartment_params,
        request.ke_tlag,
        request.ka_harmonic,
        request.ka_harmonic_amplitude,
        request.ka_harmonic_frequency,
        request.ke_harmonic,
        request.ke_harmonic_amplitude,
        request.ke_harmonic_frequency,
        request.absorption_type,
        request.elimination_model,
        request.vmax,
        request.km,
    )


def _steady_state_metrics(
    c: np.ndarray,
    t: np.ndarray,
    request: SimulationRequest,
    effective_ke: float,
) -> Dict:
    """
    Summarize the last dosing interval as steady-state peak/trough/average,
    plus the linear accumulation ratio and a half-life-based readiness flag.
    """
    tau = request.dosing_interval
    last_start = (request.n_doses - 1) * tau
    window_end = min(last_start + tau, t[-1])

    mask = (t >= last_start) & (t <= window_end)
    if mask.sum() < 2:
        # Dosing interval falls outside the window — summarize the tail instead.
        mask = t >= max(t[-1] - tau, 0.0)
    c_window = c[mask]
    t_window = t[mask]

    css_max = float(np.max(c_window))
    css_min = float(np.min(c_window))
    span = float(t_window[-1] - t_window[0])
    css_avg = float(trapezoid(c_window, t_window) / span) if span > 0 else css_max

    # Accumulation ratio and steady-state readiness are defined for linear PK.
    accumulation_ratio = None
    steady_state_reached = None
    if request.elimination_model == "linear" and effective_ke > 0:
        accumulation_ratio = float(1.0 / (1.0 - np.exp(-effective_ke * tau)))
        half_life = np.log(2) / effective_ke
        steady_state_reached = bool(last_start >= 5 * half_life)

    return {
        "css_max": css_max,
        "css_min": css_min,
        "css_avg": css_avg,
        "accumulation_ratio": accumulation_ratio,
        "steady_state_reached": steady_state_reached,
    }


def calculate_effect(
    concentration: np.ndarray,
    pd_model: str,
    t: Optional[np.ndarray] = None,
    emax: float = 100,
    ec50: float = 10,
    gamma: float = 1,
    e0: float = 0,
    kin: float = 0.1,
    kout: float = 0.05,
) -> np.ndarray:
    """
    Calculate pharmacodynamic effect from concentration.

    Args:
        concentration: Concentration array
        pd_model: PD model type
        t: Time array (required for indirect model)
        emax: Maximum effect
        ec50: EC50
        gamma: Hill coefficient
        e0: Baseline effect
        kin: Synthesis rate (indirect model)
        kout: Elimination rate (indirect model)

    Returns:
        Effect array
    """
    if pd_model == "none":
        return PDModel.none_effect(concentration)
    elif pd_model == "emax":
        return PDModel.direct_emax(concentration, emax, ec50, e0)
    elif pd_model in ["sigmoidal", "dose_response"]:
        return PDModel.sigmoidal_emax(concentration, emax, ec50, gamma, e0)
    elif pd_model == "indirect":
        if t is None:
            t = np.arange(len(concentration))
        return PDModel.indirect_model(t, concentration, emax, ec50, kin, kout, e0)
    else:
        return PDModel.none_effect(concentration)


def execute_population_simulation(
    base_request: SimulationRequest,
    n_simulations: int = 1000,
    parameter_cv: Optional[Dict[str, float]] = None,
    therapeutic_min: float = 0,
    therapeutic_max: float = 100,
) -> Dict:
    """
    Execute Monte Carlo population simulation.

    Args:
        base_request: Base simulation parameters
        n_simulations: Number of simulations
        parameter_cv: Coefficient of variation for each parameter
        therapeutic_min: Lower therapeutic threshold
        therapeutic_max: Upper therapeutic threshold

    Returns:
        Dictionary with percentile bands and statistics
    """
    if parameter_cv is None:
        parameter_cv = {"vd": 0.25, "cl": 0.30, "ke": 0.30, "ka": 0.25}

    # Ensure n_simulations is in valid range
    n_simulations = max(1, min(n_simulations, 10000))

    # Time array (use base request duration)
    t = np.linspace(0, base_request.duration, base_request.time_points)

    # Store all simulations
    concentrations = []
    cmax_values = []
    auc_values = []
    half_life_values = []

    # Vectorize parameter sampling once instead of one draw per iteration.
    has_ke = "ke" in parameter_cv and base_request.ke > 0
    vd_samples = _sample_log_normal_array(base_request.vd, parameter_cv.get("vd"), n_simulations)
    cl_samples = _sample_log_normal_array(base_request.cl, parameter_cv.get("cl"), n_simulations)
    ke_samples = (
        _sample_log_normal_array(base_request.ke, parameter_cv.get("ke"), n_simulations)
        if has_ke
        else None
    )
    ka_samples = _sample_log_normal_array(base_request.ka, parameter_cv.get("ka"), n_simulations)

    for i in range(n_simulations):
        update: Dict[str, float] = {
            "vd": vd_samples[i],
            "cl": cl_samples[i],
            "ka": ka_samples[i],
        }
        if ke_samples is not None:
            update["ke"] = ke_samples[i]

        # Shallow copy with field overrides — ~10× cheaper than deep copy + setattr.
        sampled_request = base_request.model_copy(update=update)
        response = execute_simulation(sampled_request)

        concentrations.append(response.concentration)
        cmax_values.append(response.cmax)
        auc_values.append(response.auc)
        half_life_values.append(response.half_life)

    # Convert to numpy arrays
    concentrations = np.array(concentrations)
    cmax_values = np.array(cmax_values)
    auc_values = np.array(auc_values)
    half_life_values = np.array(half_life_values)

    # Calculate percentiles
    mean_conc = np.mean(concentrations, axis=0)
    median_conc = np.median(concentrations, axis=0)
    p5_conc = np.percentile(concentrations, 5, axis=0)
    p25_conc = np.percentile(concentrations, 25, axis=0)
    p75_conc = np.percentile(concentrations, 75, axis=0)
    p95_conc = np.percentile(concentrations, 95, axis=0)

    # Calculate probability of target attainment
    target_attainment = np.sum(
        (concentrations >= therapeutic_min) & (concentrations <= therapeutic_max)
    ) / (n_simulations * len(t))
    pta = float(target_attainment * 100)

    # Sample individual simulations for display
    sample_size = min(100, n_simulations)
    sample_indices = np.random.choice(n_simulations, sample_size, replace=False)
    individual_samples = [concentrations[i].tolist() for i in sample_indices]

    return {
        "mean_concentration": mean_conc.tolist(),
        "median_concentration": median_conc.tolist(),
        "p5_concentration": p5_conc.tolist(),
        "p25_concentration": p25_conc.tolist(),
        "p75_concentration": p75_conc.tolist(),
        "p95_concentration": p95_conc.tolist(),
        "time": t.tolist(),
        "individual_simulations": individual_samples,
        "pta": pta,
        "mean_cmax": float(np.mean(cmax_values)),
        "mean_auc": float(np.mean(auc_values)),
        "mean_half_life": float(np.mean(half_life_values)),
    }


def execute_sensitivity_analysis(request: SimulationRequest) -> Dict:
    """
    Perform one-way sensitivity analysis (tornado plot data).

    Args:
        request: SimulationRequest with baseline parameters

    Returns:
        Dictionary with sensitivity indices for each parameter
    """
    # Execute baseline simulation
    baseline_response = execute_simulation(request)
    baseline_cmax = baseline_response.cmax
    baseline_auc = baseline_response.auc
    baseline_tmax = baseline_response.tmax

    # Parameters to analyze
    params_to_analyze = {
        "dose": request.dose,
        "vd": request.vd,
        "cl": request.cl,
        "ka": request.ka,
        "ke": request.ke if request.ke > 0 else (request.cl / request.vd),
    }

    sensitivity_results = {
        "parameters": [],
        "cmax_sensitivity": [],
        "auc_sensitivity": [],
        "tmax_sensitivity": [],
    }

    # One-way sensitivity: vary each parameter ±1 SD
    for param_name, param_value in params_to_analyze.items():
        if param_value <= 0:
            continue

        # Standard deviation (assume CV = 0.2 for standard deviation)
        sd = param_value * 0.2

        # Shallow copy with single-field override avoids ~deep-copy cost per scenario.
        response_high = execute_simulation(
            request.model_copy(update={param_name: param_value + sd})
        )
        response_low = execute_simulation(
            request.model_copy(update={param_name: param_value - sd})
        )

        # Calculate sensitivity as percent change
        cmax_sensitivity = (
            100
            * (response_high.cmax - response_low.cmax)
            / (2 * baseline_cmax)
            if baseline_cmax > 0
            else 0
        )
        auc_sensitivity = (
            100
            * (response_high.auc - response_low.auc)
            / (2 * baseline_auc)
            if baseline_auc > 0
            else 0
        )
        tmax_sensitivity = (
            100
            * (response_high.tmax - response_low.tmax)
            / (2 * baseline_tmax)
            if baseline_tmax > 0
            else 0
        )

        sensitivity_results["parameters"].append(param_name)
        sensitivity_results["cmax_sensitivity"].append(cmax_sensitivity)
        sensitivity_results["auc_sensitivity"].append(auc_sensitivity)
        sensitivity_results["tmax_sensitivity"].append(tmax_sensitivity)

    return sensitivity_results


def estimate_parameters(
    observed_times: List[float],
    observed_concentrations: List[float],
    initial_guess: Dict[str, float],
    route: str = "IV",
    compartments: int = 1,
) -> Dict:
    """
    Estimate parameters from observed concentration-time data.

    Uses L-BFGS-B optimization.

    Args:
        observed_times: Times of observations
        observed_concentrations: Observed concentrations
        initial_guess: Initial parameter guesses
        route: Route of administration
        compartments: Number of compartments

    Returns:
        Dictionary with estimated parameters and goodness-of-fit
    """
    # Create a base request for simulation
    base_request = SimulationRequest(
        dose=initial_guess.get("dose", 1000),
        route=route,
        compartments=compartments,
        vd=initial_guess.get("vd", 50),
        cl=initial_guess.get("cl", 5),
        ke=initial_guess.get("ke", 0),
        ka=initial_guess.get("ka", 1.5),
        duration=max(observed_times) * 1.5,
        time_points=int(len(observed_times) * 10),
    )

    initial_values = np.array([
        initial_guess.get("vd", 50),
        initial_guess.get("cl", 5),
        initial_guess.get("ka", 1.5),
    ])

    def objective(param_values):
        """Objective function: sum of squared residuals"""
        # Update request with new parameter values
        request = base_request.model_copy(deep=True)
        request.vd = param_values[0]
        request.cl = param_values[1]
        request.ka = param_values[2]

        # Execute simulation
        response = execute_simulation(request)

        # Interpolate simulated concentrations at observed times
        simulated = np.interp(observed_times, response.time, response.concentration)

        # Calculate sum of squared residuals
        residuals = simulated - np.array(observed_concentrations)
        ssr = np.sum(residuals**2)

        return ssr

    # Bounds for parameters
    bounds = [(0.01, 500), (0.001, 100), (0.01, 10)]  # vd, cl, ka

    # Optimize
    result = minimize(
        objective,
        initial_values,
        method="L-BFGS-B",
        bounds=bounds,
        options={"maxiter": 100},
    )

    # Get best-fit parameters
    best_params = result.x
    request_best = base_request.model_copy(deep=True)
    request_best.vd = best_params[0]
    request_best.cl = best_params[1]
    request_best.ka = best_params[2]

    # Get predicted concentrations
    response_best = execute_simulation(request_best)
    predicted = np.interp(
        observed_times, response_best.time, response_best.concentration
    )

    # Calculate goodness-of-fit metrics
    observed_array = np.array(observed_concentrations)
    residuals = predicted - observed_array
    rmse = float(np.sqrt(np.mean(residuals**2)))

    # R-squared
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((observed_array - np.mean(observed_array))**2)
    r_squared = float(1 - (ss_res / ss_tot)) if ss_tot > 0 else 0

    return {
        "estimated_params": {
            "vd": float(best_params[0]),
            "cl": float(best_params[1]),
            "ka": float(best_params[2]),
        },
        "predicted_concentration": predicted.tolist(),
        "time": observed_times,
        "rmse": rmse,
        "r_squared": r_squared,
    }


def sample_log_normal(base_value: float, cv: float) -> float:
    """
    Sample a single value from a log-normal distribution.

    For log-normal: CV = sqrt(exp(sigma^2) - 1)  →  sigma = sqrt(ln(CV^2 + 1))
    """
    if cv <= 0 or base_value <= 0:
        return base_value

    sigma = np.sqrt(np.log(cv**2 + 1))
    mu = np.log(base_value) - 0.5 * sigma**2
    return float(np.exp(np.random.normal(mu, sigma)))


def _sample_log_normal_array(
    base_value: float, cv: Optional[float], size: int
) -> np.ndarray:
    """Vectorized log-normal draw. Returns a constant array if cv is missing/zero."""
    if cv is None or cv <= 0 or base_value <= 0:
        return np.full(size, base_value, dtype=float)
    sigma = np.sqrt(np.log(cv**2 + 1))
    mu = np.log(base_value) - 0.5 * sigma**2
    return np.exp(np.random.normal(mu, sigma, size=size))
