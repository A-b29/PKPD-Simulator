"""
Patient covariate endpoints — individualized dosing previews.
"""

import numpy as np
from fastapi import APIRouter, HTTPException

from app.schemas import CovariateAdjustmentRequest, CovariateAdjustmentResponse
from app.services.covariates import apply_covariates

router = APIRouter(prefix="/api", tags=["Patient"])


def _half_life(vd: float, cl: float) -> float:
    """Elimination half-life from Vd and CL (ke = CL/Vd)."""
    ke = cl / vd
    return float(np.log(2) / ke) if ke > 0 else float("inf")


@router.post("/patient/covariates", response_model=CovariateAdjustmentResponse)
async def adjust_for_covariates(request: CovariateAdjustmentRequest):
    """
    Preview how patient covariates scale population Vd/CL.

    Applies allometric (weight) scaling and renal-function scaling
    (with Cockcroft-Gault CrCl estimation) and returns a before/after view.
    """
    try:
        adjusted_vd, adjusted_cl, info = apply_covariates(
            request.vd, request.cl, request.covariates
        )
        return CovariateAdjustmentResponse(
            original_vd=request.vd,
            original_cl=request.cl,
            adjusted_vd=adjusted_vd,
            adjusted_cl=adjusted_cl,
            estimated_crcl=info.get("crcl"),
            original_half_life=_half_life(request.vd, request.cl),
            adjusted_half_life=_half_life(adjusted_vd, adjusted_cl),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Covariate adjustment failed: {str(e)}"
        )
