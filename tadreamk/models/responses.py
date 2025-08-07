"""
Response models for TadReamk API.

This module contains specific response models for different API endpoints,
providing type-safe interfaces for API responses.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from pydantic import Field

from .base import BaseResponse, PaginatedResponse


class APIResponse(BaseResponse):
    """
    Generic API response model.

    This model can be used for responses that don't have a specific
    response model defined.
    """

    data: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Response data payload"
    )

    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional metadata about the response"
    )


class ErrorResponse(BaseResponse):
    """
    Error response model for API errors.

    This model provides detailed information about API errors including
    error codes, debugging information, and suggested actions.
    """

    success: bool = Field(default=False)

    error_code: Optional[str] = Field(
        default=None,
        description="Machine-readable error code"
    )

    error_type: Optional[str] = Field(
        default=None,
        description="Category of error (e.g., validation, authentication)"
    )

    error_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional error details and context"
    )

    suggested_action: Optional[str] = Field(
        default=None,
        description="Suggested action to resolve the error"
    )

    documentation_url: Optional[str] = Field(
        default=None,
        description="URL to relevant documentation"
    )

    support_reference: Optional[str] = Field(
        default=None,
        description="Reference ID for support inquiries"
    )


class HealthResponse(BaseResponse):
    """
    Health check response model.

    This model provides information about the API's health status
    and operational metrics.
    """

    status: str = Field(
        description="Health status (healthy, degraded, unhealthy)"
    )

    uptime_seconds: Optional[int] = Field(
        default=None,
        description="API uptime in seconds"
    )

    version: Optional[str] = Field(
        default=None,
        description="API version"
    )

    environment: Optional[str] = Field(
        default=None,
        description="Environment (production, staging, development)"
    )

    services: Optional[Dict[str, str]] = Field(
        default=None,
        description="Status of dependent services"
    )

    metrics: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Performance and operational metrics"
    )


class InfoResponse(BaseResponse):
    """
    API information response model.

    This model provides detailed information about the API including
    capabilities, limits, and configuration.
    """

    name: str = Field(
        description="API name"
    )

    version: str = Field(
        description="API version"
    )

    description: Optional[str] = Field(
        default=None,
        description="API description"
    )

    documentation_url: Optional[str] = Field(
        default=None,
        description="URL to API documentation"
    )

    support_url: Optional[str] = Field(
        default=None,
        description="URL for support and help"
    )

    rate_limits: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Rate limiting information"
    )

    features: Optional[List[str]] = Field(
        default=None,
        description="List of available features and capabilities"
    )

    endpoints: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="List of available API endpoints"
    )

    authentication: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Authentication requirements and methods"
    )

    limits: Optional[Dict[str, Any]] = Field(
        default=None,
        description="API usage limits and quotas"
    )


class ListResponse(PaginatedResponse):
    """
    Generic list response model for paginated endpoints.

    This model can be used for any endpoint that returns a list
    of items with pagination.
    """

    items: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of items in the current page"
    )

    def get_items(self) -> List[Dict[str, Any]]:
        """
        Get the list of items.

        Returns:
            List of items in the response
        """
        return self.items

    def get_item_count(self) -> int:
        """
        Get the number of items in the current page.

        Returns:
            Number of items in the current page
        """
        return len(self.items)


class StatusResponse(BaseResponse):
    """
    Status response model for operations that return status information.

    This model provides information about the status of operations,
    resources, or system components.
    """

    status: str = Field(
        description="Status value (e.g., active, inactive, pending)"
    )

    status_code: Optional[int] = Field(
        default=None,
        description="Numeric status code"
    )

    status_message: Optional[str] = Field(
        default=None,
        description="Human-readable status message"
    )

    last_updated: Optional[datetime] = Field(
        default=None,
        description="When the status was last updated"
    )

    next_update: Optional[datetime] = Field(
        default=None,
        description="When the next status update is expected"
    )

    details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional status details"
    )


class ValidationResponse(BaseResponse):
    """
    Validation response model for input validation endpoints.

    This model provides detailed information about validation
    results including errors and warnings.
    """

    valid: bool = Field(
        description="Whether the input passed validation"
    )

    errors: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="List of validation errors"
    )

    warnings: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="List of validation warnings"
    )

    field_errors: Optional[Dict[str, List[str]]] = Field(
        default=None,
        description="Field-specific validation errors"
    )

    suggestions: Optional[List[str]] = Field(
        default=None,
        description="Suggestions for fixing validation issues"
    )

    def has_errors(self) -> bool:
        """
        Check if there are validation errors.

        Returns:
            True if there are validation errors, False otherwise
        """
        return bool(self.errors) or bool(self.field_errors)

    def has_warnings(self) -> bool:
        """
        Check if there are validation warnings.

        Returns:
            True if there are validation warnings, False otherwise
        """
        return bool(self.warnings)

    def get_all_errors(self) -> List[str]:
        """
        Get all error messages as a flat list.

        Returns:
            List of all error messages
        """
        all_errors = []

        # Add general errors
        if self.errors:
            for error in self.errors:
                if isinstance(error, dict) and 'message' in error:
                    all_errors.append(error['message'])
                else:
                    all_errors.append(str(error))

        # Add field errors
        if self.field_errors:
            for field, field_error_list in self.field_errors.items():
                for error in field_error_list:
                    all_errors.append(f"{field}: {error}")

        return all_errors
