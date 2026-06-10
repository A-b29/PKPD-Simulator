"""
Security utilities for PKPD Simulator API.
Includes rate limiting, input validation, and error handling.
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import logging

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


def rate_limit_error_handler(request: Request, exc: RateLimitExceeded):
    """
    Custom error handler for rate limit exceeded.
    
    Args:
        request: HTTP request
        exc: RateLimitExceeded exception
        
    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=429,
        content={
            "error": "Too Many Requests",
            "message": "Rate limit exceeded. Please try again later.",
            "detail": str(exc.detail),
        },
    )


class ValidationError(HTTPException):
    """Custom validation error for API responses."""

    def __init__(self, detail: str):
        super().__init__(status_code=422, detail=detail)


def validate_numeric_param(
    value: float, min_value: float = None, max_value: float = None, param_name: str = "parameter"
) -> float:
    """
    Validate and sanitize numeric parameter.
    
    Args:
        value: Value to validate
        min_value: Minimum allowed value
        max_value: Maximum allowed value
        param_name: Parameter name for error messages
        
    Returns:
        Validated value
        
    Raises:
        ValidationError: If validation fails
    """
    try:
        val = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{param_name} must be numeric")

    if min_value is not None and val < min_value:
        raise ValidationError(f"{param_name} must be >= {min_value}")

    if max_value is not None and val > max_value:
        raise ValidationError(f"{param_name} must be <= {max_value}")

    return val


def validate_string_param(
    value: str, allowed_values: list = None, param_name: str = "parameter", max_length: int = 100
) -> str:
    """
    Validate and sanitize string parameter.
    
    Args:
        value: Value to validate
        allowed_values: List of allowed values (None = no restriction)
        param_name: Parameter name for error messages
        max_length: Maximum string length
        
    Returns:
        Validated value
        
    Raises:
        ValidationError: If validation fails
    """
    if not isinstance(value, str):
        raise ValidationError(f"{param_name} must be string")

    if len(value) > max_length:
        raise ValidationError(f"{param_name} exceeds maximum length of {max_length}")

    if allowed_values and value.lower() not in [v.lower() for v in allowed_values]:
        raise ValidationError(f"{param_name} must be one of {allowed_values}")

    return value.strip()


def sanitize_error_message(error: Exception) -> str:
    """
    Sanitize error message to avoid leaking sensitive information.
    
    Args:
        error: Exception to sanitize
        
    Returns:
        Safe error message
    """
    error_str = str(error).lower()

    # Don't expose file paths, database details, etc.
    if any(keyword in error_str for keyword in ["path", "directory", "postgresql", "database"]):
        return "Internal server error"

    # Allow specific validation errors
    if "validation" in error_str or "invalid" in error_str:
        return str(error)

    return "An unexpected error occurred"


def log_request_safely(request: Request, user_id: str = None) -> None:
    """
    Log API request safely without sensitive data.
    
    Args:
        request: HTTP request
        user_id: Optional user identifier
    """
    logger.info(
        f"API Request - Method: {request.method}, Path: {request.url.path}, Client: {get_remote_address(request)}"
    )


def create_safe_response(
    success: bool, message: str = "", data: dict = None, error: str = None
) -> dict:
    """
    Create a standardized safe API response.
    
    Args:
        success: Whether operation succeeded
        message: Status message
        data: Response data (if successful)
        error: Error message (if failed)
        
    Returns:
        Standardized response dictionary
    """
    response = {
        "success": success,
        "message": message or ("Operation completed successfully" if success else "Operation failed"),
    }

    if data is not None:
        response["data"] = data

    if error is not None:
        response["error"] = error

    return response
