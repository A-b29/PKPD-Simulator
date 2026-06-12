"""
FastAPI application factory.
Creates and configures the main FastAPI app with all routes.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import logging

from app.routes import simulation, drugs, health, patient, interactions, history
from app.db.database import init_db

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables for simulation-history persistence on startup."""
    init_db()
    yield


# Create FastAPI app instance
app = FastAPI(
    title="PKPD Simulator API",
    description="Advanced Multi-Compartment Pharmacokinetic/Pharmacodynamic Simulator",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Add rate limiter to app state
app.state.limiter = limiter

# ==================== MIDDLEWARE ====================

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== EXCEPTION HANDLERS ====================


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle validation errors with sanitized response.
    """
    logger.info("Validation error on %s: %s", request.url.path, exc.errors())
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "errors": [
                {"field": str(error["loc"]), "message": error["msg"]}
                for error in exc.errors()
            ],
        },
    )


@app.exception_handler(RateLimitExceeded)
async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
    """
    Handle rate limit exceeded errors.
    """
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Too many requests",
            "message": "Rate limit exceeded. Please try again later.",
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected errors with sanitization.
    """
    logger.exception("Unexpected error on %s", request.url.path)

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
        },
    )


# ==================== ROUTE REGISTRATION ====================

# Health checks
app.include_router(health.router)

# Simulation endpoints
app.include_router(simulation.router)

# Drug database endpoints
app.include_router(drugs.router)

# Patient covariate endpoints
app.include_router(patient.router)

# Drug-drug interaction endpoints
app.include_router(interactions.router)

# Simulation-history persistence endpoints
app.include_router(history.router)

# ==================== ROOT ENDPOINTS ====================


@app.get("/")
async def root():
    """
    API root endpoint.

    Returns:
        Welcome message and API information
    """
    return {
        "message": "PKPD Simulator API v2.0.0",
        "description": "Advanced pharmacokinetic/pharmacodynamic simulation engine",
        "docs": "/api/docs",
        "endpoints": {
            "simulation": "/api/simulate",
            "population": "/api/simulate/population",
            "sensitivity": "/api/analyze/sensitivity",
            "metrics": "/api/calculate/metrics",
            "parameters": "/api/estimate/parameters",
            "covariates": "/api/patient/covariates",
            "interactions": "/api/interactions",
            "history": "/api/history",
            "drugs": "/api/drugs",
            "health": "/api/health",
        },
    }

