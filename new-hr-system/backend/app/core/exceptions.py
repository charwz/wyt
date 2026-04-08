"""
Custom exceptions for the application.
"""
from typing import Any, Dict, Optional


class AppException(Exception):
    """Base exception for the application."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(AppException):
    """Exception for not found resources."""

    def __init__(
        self,
        resource: str = "Resource",
        identifier: Optional[str] = None
    ):
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} with id '{identifier}' not found"

        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND"
        )


class ValidationException(AppException):
    """Exception for validation errors."""

    def __init__(
        self,
        message: str = "Validation error",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            status_code=422,
            error_code="VALIDATION_ERROR",
            details=details
        )


class AuthenticationException(AppException):
    """Exception for authentication errors."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="AUTHENTICATION_FAILED"
        )


class AuthorizationException(AppException):
    """Exception for authorization errors."""

    def __init__(self, message: str = "Permission denied"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="PERMISSION_DENIED"
        )


class DuplicateException(AppException):
    """Exception for duplicate resources."""

    def __init__(
        self,
        resource: str = "Resource",
        field: str = "field"
    ):
        super().__init__(
            message=f"{resource} with this {field} already exists",
            status_code=409,
            error_code="DUPLICATE_RESOURCE"
        )


class BusinessException(AppException):
    """Exception for business logic errors."""

    def __init__(
        self,
        message: str,
        error_code: str = "BUSINESS_ERROR"
    ):
        super().__init__(
            message=message,
            status_code=400,
            error_code=error_code
        )
