"""
Custom Exception Classes and Standard Error Handlers for AI SQL Assistant.
"""

from typing import Any, Optional


class AppException(Exception):
    """Base application exception."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: Optional[Any] = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


class NotFoundError(AppException):
    """Resource not found exception (HTTP 404)."""

    def __init__(self, resource_type: str, resource_id: Any):
        super().__init__(
            code=f"{resource_type.upper()}_NOT_FOUND",
            message=f"{resource_type} with ID '{resource_id}' was not found.",
            status_code=404,
        )


class ValidationError(AppException):
    """Validation or business logic error (HTTP 422 / 400)."""

    def __init__(self, message: str, code: str = "VALIDATION_ERROR", details: Optional[Any] = None):
        super().__init__(
            code=code,
            message=message,
            status_code=400,
            details=details,
        )


class DatabaseError(AppException):
    """Database connectivity or query failure (HTTP 500 / 503)."""

    def __init__(self, message: str = "A database error occurred.", details: Optional[Any] = None):
        super().__init__(
            code="DATABASE_ERROR",
            message=message,
            status_code=500,
            details=details,
        )


class AIConfigurationError(AppException):
    """AI / OpenAI configuration is missing or invalid (HTTP 503)."""

    def __init__(
        self,
        message: str = "OpenAI service is not configured. Please provide a valid OPENAI_API_KEY.",
        details: Optional[Any] = None,
    ):
        super().__init__(
            code="AI_NOT_CONFIGURED",
            message=message,
            status_code=503,
            details=details,
        )


class AIServiceError(AppException):
    """AI / OpenAI API upstream error, timeout, or rate-limiting (HTTP 502 / 504)."""

    def __init__(
        self,
        message: str = "OpenAI service encountered an error while processing request.",
        code: str = "AI_SERVICE_ERROR",
        status_code: int = 502,
        details: Optional[Any] = None,
    ):
        super().__init__(
            code=code,
            message=message,
            status_code=status_code,
            details=details,
        )
