"""
TadReamk SDK exception classes.

This module defines the exception hierarchy for the TadReamk SDK, providing
structured error handling for different types of API and client errors.
"""

from typing import Optional, Dict, Any


class TadReamkError(Exception):
    """
    Base exception class for all TadReamk SDK errors.

    This is the parent class for all exceptions raised by the TadReamk SDK.
    """

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Initialize TadReamkError.

        Args:
            message: Human-readable error message
            status_code: HTTP status code if applicable
            response_data: Raw response data from the API
        """
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_data = response_data or {}


class TadReamkAPIError(TadReamkError):
    """
    Exception raised for API-related errors.

    This includes HTTP errors, invalid responses, and server-side issues.
    """


class TadReamkAuthenticationError(TadReamkError):
    """
    Exception raised for authentication-related errors.

    This includes invalid API keys, expired tokens, and authorization failures.
    """


class TadReamkValidationError(TadReamkError):
    """
    Exception raised for input validation errors.

    This includes invalid parameters, missing required fields, and data
    format errors.
    """


class TadReamkConnectionError(TadReamkError):
    """
    Exception raised for connection-related errors.

    This includes network timeouts, DNS resolution failures, and connection
    refused errors.
    """


class TadReamkRateLimitError(TadReamkAPIError):
    """
    Exception raised when rate limits are exceeded.

    This includes information about retry timing when available.
    """

    def __init__(
        self,
        message: str,
        retry_after: Optional[int] = None,
        status_code: Optional[int] = None,
        response_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Initialize TadReamkRateLimitError.

        Args:
            message: Human-readable error message
            retry_after: Seconds to wait before retrying
            status_code: HTTP status code
            response_data: Raw response data from the API
        """
        super().__init__(message, status_code, response_data)
        self.retry_after = retry_after


class TadReamkServerError(TadReamkAPIError):
    """
    Exception raised for server-side errors (5xx status codes).

    This includes internal server errors, service unavailable, and other
    server-side issues.
    """


class TadReamkClientError(TadReamkAPIError):
    """
    Exception raised for client-side errors (4xx status codes).

    This includes bad requests, not found errors, and other client-side
    issues.
    """


class TadReamkConfigurationError(TadReamkError):
    """
    Exception raised for configuration-related errors.

    This includes missing configuration, invalid settings, and environment
    setup issues.
    """


class TadReamkTimeoutError(TadReamkConnectionError):
    """
    Exception raised when requests timeout.

    This includes both connection timeouts and read timeouts.
    """
