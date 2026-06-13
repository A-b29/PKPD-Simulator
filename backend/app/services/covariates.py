"""
Patient covariate scaling for individualized PK parameters.

Implements the standard relationships taught in clinical pharmacokinetics:

* Allometric (body-size) scaling of Vd and CL.
* Renal-function scaling of the renal fraction of clearance, with creatinine
  clearance estimated by the Cockcroft-Gault equation when not supplied.

These let the simulator move from population (typical) parameters to a specific
patient described by weight, age, sex and renal function.
"""

from typing import Dict, Optional, Tuple

# Reference (population "typical") values.
REF_WEIGHT_KG = 70.0
NORMAL_CRCL_ML_MIN = 120.0
ALLOMETRIC_CL_EXPONENT = 0.75
ALLOMETRIC_VD_EXPONENT = 1.0


def estimate_crcl(
    weight: float, age: float, sex: str, serum_creatinine: Optional[float]
) -> Optional[float]:
    """
    Estimate creatinine clearance (mL/min) via the Cockcroft-Gault equation.

    CrCl = ((140 - age) * weight * sex_factor) / (72 * Scr)

    where sex_factor is 0.85 for female patients. Returns None when serum
    creatinine is unavailable (so the renal term is simply skipped).
    """
    if serum_creatinine is None or serum_creatinine <= 0:
        return None
    sex_factor = 0.85 if str(sex).lower() == "female" else 1.0
    crcl = ((140 - age) * weight * sex_factor) / (72 * serum_creatinine)
    return max(crcl, 0.0)


def apply_covariates(vd: float, cl: float, covariates) -> Tuple[float, float, Dict]:
    """
    Scale population Vd/CL to an individual patient using covariates.

    Args:
        vd: Population volume of distribution (L)
        cl: Population clearance (L/h)
        covariates: PatientCovariates instance

    Returns:
        (adjusted_vd, adjusted_cl, info) where ``info`` carries the effective
        creatinine clearance used (``crcl``) for auditing/UI display.
    """
    size = covariates.weight / REF_WEIGHT_KG
    vd_adj = vd * (size ** ALLOMETRIC_VD_EXPONENT)
    cl_adj = cl * (size ** ALLOMETRIC_CL_EXPONENT)

    estimated_crcl = estimate_crcl(
        covariates.weight,
        covariates.age,
        covariates.sex,
        covariates.serum_creatinine,
    )
    # An explicitly supplied CrCl overrides the Cockcroft-Gault estimate.
    crcl = covariates.crcl if covariates.crcl is not None else estimated_crcl

    if crcl is not None and covariates.renal_fraction > 0:
        renal_factor = crcl / NORMAL_CRCL_ML_MIN
        cl_adj = cl_adj * (
            (1 - covariates.renal_fraction) + covariates.renal_fraction * renal_factor
        )

    return vd_adj, cl_adj, {"crcl": crcl}
