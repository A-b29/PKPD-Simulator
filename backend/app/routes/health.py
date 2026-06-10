"""
Health and status check endpoints.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint for API monitoring.

    Returns:
        Status information
    """
    return {
        "status": "healthy",
        "version": "2.0.0",
        "service": "PKPD Simulator Backend",
    }


@router.get("/status")
async def get_status():
    """
    Get detailed API status.

    Returns:
        Detailed status information
    """
    return {
        "status": "operational",
        "version": "2.0.0",
        "service": "PKPD Simulator Backend API",
        "timestamp": None,
    }
