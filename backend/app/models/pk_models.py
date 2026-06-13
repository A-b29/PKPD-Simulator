"""
Pharmacokinetic (PK) and Pharmacodynamic (PD) mathematical models.
This module contains the core scientific computation engines.
"""

from typing import Dict, Optional
import numpy as np
from scipy.integrate import odeint


class HarmonicsModel:
    """
    Harmonic (time-varying) parameter modulation.
    Allows sinusoidal variations in parameters over time.
    """

    @staticmethod
    def apply_harmonic(
        base_value: float,
        t: np.ndarray,
        harmonic_enabled: bool = False,
        harmonic_amplitude: float = 0.1,
        harmonic_frequency: float = 0.1,
    ) -> np.ndarray:
        """
        Apply harmonic modulation to a parameter.

        Formula: Parameter(t) = base_value * (1 + amplitude * sin(2π * frequency * t))

        Args:
            base_value: The base parameter value
            t: Time array
            harmonic_enabled: Whether harmonics are enabled
            harmonic_amplitude: Amplitude of oscillation (0-1)
            harmonic_frequency: Frequency of oscillation (1/time units)

        Returns:
            Time-varying parameter array
        """
        if not harmonic_enabled:
            return np.ones_like(t) * base_value

        harmonic_factor = 1 + harmonic_amplitude * np.sin(
            2 * np.pi * harmonic_frequency * t
        )
        return base_value * harmonic_factor


class NCompartmentModel:
    """
    Flexible N-compartment pharmacokinetic model.
    Supports 1 to N compartments with dynamic ODEs.
    Compartment 0 is the central (measurement) compartment.
    """

    def __init__(self, n_compartments: int = 1):
        """
        Initialize N-compartment model.

        Args:
            n_compartments: Number of compartments (≥1)

        Raises:
            ValueError: If n_compartments < 1
        """
        if n_compartments < 1:
            raise ValueError("Must have at least 1 compartment")
        self.n_compartments = n_compartments

    def _distribution_derivatives(
        self,
        central_amount: float,
        peripheral_amounts: np.ndarray,
        compartment_params: Dict,
    ) -> np.ndarray:
        """Return central/peripheral transfer derivatives for amount-based states."""
        derivatives = np.zeros(self.n_compartments)

        if self.n_compartments == 1:
            return derivatives

        if self.n_compartments == 2:
            rate_pairs = [(1, "k12", "k21", 1.5, 0.5)]
        elif self.n_compartments == 3:
            rate_pairs = [
                (1, "k12", "k21", 1.5, 0.5),
                (2, "k13", "k31", 0.8, 0.3),
            ]
        else:
            rate_pairs = [
                (i, f"k0{i}", f"k{i}0", 1.0 / i, 0.5 / i)
                for i in range(1, self.n_compartments)
            ]

        for peripheral_index, from_central_key, to_central_key, from_default, to_default in rate_pairs:
            from_central = compartment_params.get(from_central_key, from_default)
            to_central = compartment_params.get(to_central_key, to_default)
            peripheral_amount = peripheral_amounts[peripheral_index - 1]

            derivatives[0] += -from_central * central_amount + to_central * peripheral_amount
            derivatives[peripheral_index] += (
                from_central * central_amount - to_central * peripheral_amount
            )

        return derivatives

    @staticmethod
    def _elimination_rate(
        c: float,
        ke_active: float,
        elimination_model: str,
        vmax: float,
        km: float,
    ) -> float:
        """
        Elimination rate expressed in concentration/time units.

        - linear:          rate = ke * C
        - michaelis_menten: rate = Vmax * C / (Km + C)   (saturable)
        """
        c = max(c, 0.0)
        if elimination_model == "michaelis_menten":
            denom = km + c
            return (vmax * c / denom) if denom > 0 else 0.0
        return ke_active * c

    def solve_iv_bolus(
        self,
        t: np.ndarray,
        dose: float,
        vd: float,
        ke: float,
        compartment_params: Optional[Dict] = None,
        ke_tlag: float = 0,
        ke_harmonic: bool = False,
        ke_harmonic_amp: float = 0.1,
        ke_harmonic_freq: float = 0.1,
        elimination_model: str = "linear",
        vmax: float = 0.0,
        km: float = 0.0,
    ) -> np.ndarray:
        """
        IV bolus administration for N-compartment model.

        Builds ODE system dynamically based on number of compartments.

        Args:
            t: Time array (hours)
            dose: Dose amount (mg)
            vd: Volume of distribution (L)
            ke: Elimination rate constant (h^-1)
            compartment_params: Dict of inter-compartmental rate constants (k12, k21, etc.)
            ke_tlag: Lag time before elimination starts (h)
            ke_harmonic: Enable harmonic modulation of ke
            ke_harmonic_amp: Amplitude of ke harmonics
            ke_harmonic_freq: Frequency of ke harmonics
            elimination_model: "linear" or "michaelis_menten" (saturable elimination)
            vmax: Maximum elimination rate for MM kinetics (µg/mL/h)
            km: Michaelis constant for MM kinetics (µg/mL)

        Returns:
            Central compartment concentration array (µg/mL)
        """
        if compartment_params is None:
            compartment_params = {}

        is_mm = elimination_model == "michaelis_menten"

        if (
            self.n_compartments == 1
            and ke_tlag == 0
            and not ke_harmonic
            and not is_mm
        ):
            return (dose / vd) * np.exp(-ke * t)

        def model(y, t_val):
            # Apply elimination delay: ke is 0 until ke_tlag
            if t_val < ke_tlag:
                ke_active = 0
            else:
                # Apply harmonics to elimination rate constant
                harmonic = HarmonicsModel.apply_harmonic(
                    1.0, np.array([t_val]), ke_harmonic, ke_harmonic_amp, ke_harmonic_freq
                )[0]
                ke_active = ke * harmonic

            dydt = self._distribution_derivatives(
                y[0], np.asarray(y[1:]), compartment_params
            )
            # IV bolus state is in concentration units, so the elimination term
            # is already in concentration/time.
            elim = 0.0 if t_val < ke_tlag else self._elimination_rate(
                y[0], ke_active, elimination_model, vmax, km
            )
            dydt[0] -= elim
            return dydt.tolist()

        y0 = [dose / vd] + [0] * (self.n_compartments - 1)
        solution = odeint(model, y0, t)
        return np.maximum(solution[:, 0], 0)  # Return central compartment

    def solve_oral_absorption(
        self,
        t: np.ndarray,
        dose: float,
        vd: float,
        ke: float,
        ka: float = 1.5,
        tlag: float = 0,
        compartment_params: Optional[Dict] = None,
        ke_tlag: float = 0,
        ka_harmonic: bool = False,
        ka_harmonic_amp: float = 0.1,
        ka_harmonic_freq: float = 0.1,
        ke_harmonic: bool = False,
        ke_harmonic_amp: float = 0.1,
        ke_harmonic_freq: float = 0.1,
        absorption_type: str = "first_order",
        elimination_model: str = "linear",
        vmax: float = 0.0,
        km: float = 0.0,
    ) -> np.ndarray:
        """
        Oral absorption for N-compartment model with optional harmonics.

        Args:
            t: Time array (hours)
            dose: Dose amount (mg)
            vd: Volume of distribution (L)
            ke: Elimination rate constant (h^-1)
            ka: Absorption rate constant (h^-1)
            tlag: Lag time before absorption (h)
            compartment_params: Dict of compartmental parameters
            ke_tlag: Elimination lag time (h)
            ka_harmonic: Enable harmonic modulation of ka
            ka_harmonic_amp: Amplitude of ka harmonics
            ka_harmonic_freq: Frequency of ka harmonics
            ke_harmonic: Enable harmonic modulation of ke
            ke_harmonic_amp: Amplitude of ke harmonics
            ke_harmonic_freq: Frequency of ke harmonics
            absorption_type: "first_order", "transit", or "zero_order"

        Returns:
            Central compartment concentration array (µg/mL)
        """
        if compartment_params is None:
            compartment_params = {}

        if absorption_type == "transit":
            return self._solve_transit_absorption(
                t,
                dose,
                vd,
                ke,
                ka,
                tlag,
                compartment_params,
                ke_tlag,
                ka_harmonic,
                ka_harmonic_amp,
                ka_harmonic_freq,
                ke_harmonic,
                ke_harmonic_amp,
                ke_harmonic_freq,
                elimination_model,
                vmax,
                km,
            )

        if absorption_type == "zero_order":
            return self._solve_zero_order_absorption(
                t,
                dose,
                vd,
                ke,
                tlag,
                compartment_params,
                ke_tlag,
                ke_harmonic,
                ke_harmonic_amp,
                ke_harmonic_freq,
                elimination_model,
                vmax,
                km,
            )

        def model(y, t_val):
            # Apply harmonics
            ka_harm = HarmonicsModel.apply_harmonic(
                1.0, np.array([t_val]), ka_harmonic, ka_harmonic_amp, ka_harmonic_freq
            )[0]

            # Apply elimination delay: ke is 0 until ke_tlag
            if t_val < ke_tlag:
                ke_eff = 0
            else:
                ke_harm = HarmonicsModel.apply_harmonic(
                    1.0, np.array([t_val]), ke_harmonic, ke_harmonic_amp, ke_harmonic_freq
                )[0]
                ke_eff = ke * ke_harm

            ka_eff = ka * ka_harm

            distribution = self._distribution_derivatives(
                y[1], np.asarray(y[2:]), compartment_params
            )
            # Central compartment is in amount units here, so convert the
            # concentration-based elimination rate back to amount (× Vd).
            elim_amt = 0.0 if t_val < ke_tlag else vd * self._elimination_rate(
                y[1] / vd, ke_eff, elimination_model, vmax, km
            )
            distribution[0] += ka_eff * y[0] - elim_amt
            dydt = [-ka_eff * y[0], *distribution.tolist()]
            return dydt

        # Initial conditions: dose in absorption compartment
        y0 = [dose] + [0] * self.n_compartments
        t_shifted = np.maximum(t - tlag, 0)

        # Solve ODE
        solution = odeint(model, y0, t_shifted)
        c_shifted = np.maximum(solution[:, 1] / vd, 0)

        # Apply lag time
        c = np.where(t >= tlag, c_shifted, 0)
        return c

    def _solve_transit_absorption(
        self,
        t: np.ndarray,
        dose: float,
        vd: float,
        ke: float,
        ka: float = 1.5,
        tlag: float = 0,
        compartment_params: Optional[Dict] = None,
        ke_tlag: float = 0,
        ka_harmonic: bool = False,
        ka_harmonic_amp: float = 0.1,
        ka_harmonic_freq: float = 0.1,
        ke_harmonic: bool = False,
        ke_harmonic_amp: float = 0.1,
        ke_harmonic_freq: float = 0.1,
        elimination_model: str = "linear",
        vmax: float = 0.0,
        km: float = 0.0,
    ) -> np.ndarray:
        """
        Transit compartment absorption model with elimination delay.

        Implements multiple transit compartments to model absorption delay.

        Args:
            t: Time array
            dose: Dose amount
            vd: Volume of distribution
            ke: Elimination rate constant
            ka: Transit rate constant
            tlag: Lag time
            compartment_params: Includes n_transit (number of transit compartments)
            ke_tlag: Elimination lag time
            ka_harmonic: Enable ka harmonics
            ka_harmonic_amp: ka amplitude
            ka_harmonic_freq: ka frequency
            ke_harmonic: Enable ke harmonics
            ke_harmonic_amp: ke amplitude
            ke_harmonic_freq: ke frequency

        Returns:
            Central compartment concentration array
        """
        n_transit = compartment_params.get("n_transit", 4)

        def model(y, t_val):
            ka_harm = HarmonicsModel.apply_harmonic(
                1.0, np.array([t_val]), ka_harmonic, ka_harmonic_amp, ka_harmonic_freq
            )[0]

            # Apply elimination delay: ke is 0 until ke_tlag
            if t_val < ke_tlag:
                ke_eff = 0
            else:
                ke_harm = HarmonicsModel.apply_harmonic(
                    1.0, np.array([t_val]), ke_harmonic, ke_harmonic_amp, ke_harmonic_freq
                )[0]
                ke_eff = ke * ke_harm

            ktr = ka * ka_harm

            dydt = [-ktr * y[0]]  # First transit
            # Transit compartments
            for i in range(1, n_transit):
                dydt.append(ktr * y[i - 1] - ktr * y[i])
            # Central (amount units → convert concentration-based elimination × Vd)
            elim_amt = 0.0 if t_val < ke_tlag else vd * self._elimination_rate(
                y[n_transit] / vd, ke_eff, elimination_model, vmax, km
            )
            dydt.append(ktr * y[n_transit - 1] - elim_amt)

            return dydt

        y0 = [dose] + [0] * (n_transit - 1) + [0]
        t_shifted = np.maximum(t - tlag, 0)
        solution = odeint(model, y0, t_shifted)
        c = np.where(t >= tlag, solution[:, n_transit] / vd, 0)
        return np.maximum(c, 0)

    def _solve_zero_order_absorption(
        self,
        t: np.ndarray,
        dose: float,
        vd: float,
        ke: float,
        tlag: float = 0,
        compartment_params: Optional[Dict] = None,
        ke_tlag: float = 0,
        ke_harmonic: bool = False,
        ke_harmonic_amp: float = 0.1,
        ke_harmonic_freq: float = 0.1,
        elimination_model: str = "linear",
        vmax: float = 0.0,
        km: float = 0.0,
    ) -> np.ndarray:
        """
        Zero-order input model with a constant absorption rate over a finite duration.
        """
        if compartment_params is None:
            compartment_params = {}

        infusion_duration = float(compartment_params.get("zero_order_duration", 1.0))
        infusion_duration = max(infusion_duration, 1e-9)
        input_rate = dose / infusion_duration

        def model(y, t_val):
            if t_val < ke_tlag:
                ke_eff = 0
            else:
                ke_harm = HarmonicsModel.apply_harmonic(
                    1.0, np.array([t_val]), ke_harmonic, ke_harmonic_amp, ke_harmonic_freq
                )[0]
                ke_eff = ke * ke_harm

            input_amount = input_rate if 0 <= t_val <= infusion_duration else 0
            dydt = self._distribution_derivatives(
                y[0], np.asarray(y[1:]), compartment_params
            )
            # Zero-order state stored as amount; convert concentration elimination × Vd.
            elim_amt = 0.0 if t_val < ke_tlag else vd * self._elimination_rate(
                y[0] / vd, ke_eff, elimination_model, vmax, km
            )
            dydt[0] += input_amount - elim_amt
            return dydt.tolist()

        y0 = [0] * self.n_compartments
        t_shifted = np.maximum(t - tlag, 0)
        solution = odeint(model, y0, t_shifted)
        c = np.where(t >= tlag, solution[:, 0] / vd, 0)
        return np.maximum(c, 0)

    def solve_multidose_1c(
        self,
        t: np.ndarray,
        dose: float,
        vd: float,
        ke: float,
        route: str = "IV",
        ka: float = 1.5,
        tlag: float = 0.0,
        n_doses: int = 1,
        dosing_interval: float = 24.0,
        elimination_model: str = "linear",
        vmax: float = 0.0,
        km: float = 0.0,
    ) -> np.ndarray:
        """
        Event-based repeated-dose solver for a 1-compartment model.

        Integrates dose-by-dose, injecting each dose at its administration time.
        Unlike superposition this stays correct under Michaelis-Menten (saturable)
        elimination, where the principle of superposition does not hold — which is
        exactly the behaviour that makes drugs like phenytoin nonlinear.

        Supports IV bolus and first-order oral absorption.

        Args:
            t: Time array (hours)
            dose: Amount of each dose (mg)
            vd: Volume of distribution (L)
            ke: Linear elimination rate constant (h^-1)
            route: "IV" or "Oral"
            ka: Absorption rate constant for oral (h^-1)
            tlag: Absorption lag time per dose for oral (h)
            n_doses: Number of repeated doses
            dosing_interval: Interval between doses (h)
            elimination_model: "linear" or "michaelis_menten"
            vmax: Maximum elimination rate for MM kinetics (µg/mL/h)
            km: Michaelis constant for MM kinetics (µg/mL)

        Returns:
            Central compartment concentration array (µg/mL)
        """
        t = np.asarray(t, dtype=float)
        t_max = float(t[-1]) if len(t) else 0.0
        is_iv = route.upper() == "IV"

        if is_iv:
            # State is concentration directly.
            def deriv(y, _t):
                return [-self._elimination_rate(y[0], ke, elimination_model, vmax, km)]

            def inject(state):
                state[0] += dose / vd

            state = np.array([0.0])
            central = lambda s: s[0]
            offset = 0.0
        else:
            # Oral first-order: state = [gut amount, central amount].
            def deriv(y, _t):
                a_gut, a_cen = y[0], y[1]
                elim_amt = vd * self._elimination_rate(
                    a_cen / vd, ke, elimination_model, vmax, km
                )
                return [-ka * a_gut, ka * a_gut - elim_amt]

            def inject(state):
                state[0] += dose

            state = np.array([0.0, 0.0])
            central = lambda s: s[1] / vd
            offset = tlag  # each dose appears in the gut after the absorption lag

        # Dose entry times within the simulation window.
        inj_times = sorted(
            et
            for et in (i * dosing_interval + offset for i in range(n_doses))
            if et <= t_max + 1e-9
        )

        out = np.empty_like(t)
        cur_t = 0.0
        inj_idx = 0
        for k, tk in enumerate(t):
            # Inject every dose scheduled at or before this time point.
            while inj_idx < len(inj_times) and inj_times[inj_idx] <= tk + 1e-9:
                ti = inj_times[inj_idx]
                if ti > cur_t:
                    state = odeint(deriv, state, np.array([cur_t, ti]))[-1]
                    cur_t = ti
                inject(state)
                inj_idx += 1
            if tk > cur_t:
                state = odeint(deriv, state, np.array([cur_t, tk]))[-1]
                cur_t = tk
            out[k] = max(central(state), 0.0)

        return out


class PDModel:
    """
    Pharmacodynamic model implementations.
    Defines relationship between concentration and effect.
    """

    @staticmethod
    def none_effect(c: np.ndarray) -> np.ndarray:
        """No effect - returns zeros."""
        return np.zeros_like(c)

    @staticmethod
    def direct_emax(c: np.ndarray, emax: float, ec50: float, e0: float = 0) -> np.ndarray:
        """
        Direct response Emax model.

        Formula: E = E0 + (Emax * C) / (EC50 + C)

        Args:
            c: Concentration array
            emax: Maximum effect
            ec50: Concentration at 50% of maximum effect
            e0: Baseline effect

        Returns:
            Effect array
        """
        effect = e0 + (emax * c) / (ec50 + np.maximum(c, 0))
        return effect

    @staticmethod
    def sigmoidal_emax(
        c: np.ndarray, emax: float, ec50: float, gamma: float = 1, e0: float = 0
    ) -> np.ndarray:
        """
        Sigmoidal Emax model (Hill equation).

        Formula: E = E0 + (Emax * C^gamma) / (EC50^gamma + C^gamma)

        Args:
            c: Concentration array
            emax: Maximum effect
            ec50: Concentration at 50% of maximum effect
            gamma: Hill coefficient (sigmoidicity)
            e0: Baseline effect

        Returns:
            Effect array
        """
        c_gamma = np.power(np.maximum(c, 0), gamma)
        ec50_gamma = ec50**gamma
        effect = e0 + (emax * c_gamma) / (ec50_gamma + c_gamma)
        return effect

    @staticmethod
    def indirect_model(
        t: np.ndarray,
        c: np.ndarray,
        emax: float,
        ec50: float,
        kin: float = 0.1,
        kout: float = 0.05,
        e0: float = 100,
    ) -> np.ndarray:
        """
        Indirect response model with effect compartment.

        Models drugs that don't directly affect the measured effect
        but alter the rate of synthesis or elimination of the effect.

        Args:
            t: Time array
            c: Concentration array
            emax: Maximum effect
            ec50: Concentration at 50% of maximum effect
            kin: Rate constant for synthesis of effect
            kout: Rate constant for elimination of effect
            e0: Baseline effect

        Returns:
            Effect array
        """

        def model(y, t_val, idx):
            if idx < len(c):
                conc = c[idx]
                inhibition = (emax * conc) / (ec50 + np.maximum(conc, 0))
            else:
                inhibition = 0
            effect = y[0]
            dEdt = kin * (1 - inhibition) - kout * effect
            return [dEdt]

        y0 = [e0]
        solution = odeint(
            lambda y, t_v: model(
                y, t_v, min(int(t_v * len(c) / (t[-1] + 1e-6)), len(c) - 1)
            ),
            y0,
            t,
        )
        return np.maximum(solution[:, 0], 0)

    @staticmethod
    def dose_response(
        c: np.ndarray, emax: float, ec50: float, gamma: float = 1, e0: float = 0
    ) -> np.ndarray:
        """
        Dose-response (logistic) model.

        Alias for sigmoidal Emax model.

        Args:
            c: Concentration array
            emax: Maximum effect
            ec50: Concentration at 50% effect
            gamma: Hill coefficient
            e0: Baseline effect

        Returns:
            Effect array
        """
        return PDModel.sigmoidal_emax(c, emax, ec50, gamma, e0)
