"""
Input validation utilities for TadReamk SDK.

This module provides validation functions for API parameters, configuration
settings, and other input data.
"""

import re
from typing import Any, Optional
from urllib.parse import urlparse

from ..exceptions import TadReamkValidationError


def validate_api_key(api_key: Any) -> str:
    """
    Validate API key format and content.

    Args:
        api_key: API key to validate

    Returns:
        Validated API key string

    Raises:
        TadReamkValidationError: If API key is invalid
    """
    if not api_key:
        raise TadReamkValidationError("API key cannot be empty or None")

    if not isinstance(api_key, str):
        raise TadReamkValidationError("API key must be a string")

    api_key = api_key.strip()

    if not api_key:
        raise TadReamkValidationError("API key cannot be empty or whitespace")

    if len(api_key) < 10:
        raise TadReamkValidationError(
            "API key appears to be too short (minimum 10 characters)"
        )

    if len(api_key) > 200:
        raise TadReamkValidationError(
            "API key appears to be too long (maximum 200 characters)"
        )

    # Check for suspicious patterns
    if api_key.lower() in ("test", "demo", "example", "placeholder"):
        raise TadReamkValidationError(
            "API key appears to be a placeholder value"
        )

    return api_key


def validate_url(url: Any, require_https: bool = True) -> str:
    """
    Validate URL format and scheme.

    Args:
        url: URL to validate
        require_https: Whether to require HTTPS scheme

    Returns:
        Validated URL string

    Raises:
        TadReamkValidationError: If URL is invalid
    """
    if not url:
        raise TadReamkValidationError("URL cannot be empty or None")

    if not isinstance(url, str):
        raise TadReamkValidationError("URL must be a string")

    url = url.strip()

    if not url:
        raise TadReamkValidationError("URL cannot be empty or whitespace")

    try:
        parsed = urlparse(url)
    except Exception as e:
        raise TadReamkValidationError(f"Invalid URL format: {e}") from e

    if not parsed.scheme:
        raise TadReamkValidationError("URL must include a scheme (http/https)")

    if require_https and parsed.scheme != "https":
        raise TadReamkValidationError("URL must use HTTPS scheme")

    if parsed.scheme not in ("http", "https"):
        raise TadReamkValidationError(
            "URL scheme must be http or https"
        )

    if not parsed.netloc:
        raise TadReamkValidationError("URL must include a valid hostname")

    return url


def validate_timeout(timeout: Any) -> int:
    """
    Validate timeout value.

    Args:
        timeout: Timeout value to validate

    Returns:
        Validated timeout as integer

    Raises:
        TadReamkValidationError: If timeout is invalid
    """
    if timeout is None:
        raise TadReamkValidationError("Timeout cannot be None")

    try:
        timeout_int = int(timeout)
    except (ValueError, TypeError) as exc:
        raise TadReamkValidationError("Timeout must be a number") from exc

    if timeout_int <= 0:
        raise TadReamkValidationError("Timeout must be positive")

    if timeout_int > 300:  # 5 minutes max
        raise TadReamkValidationError(
            "Timeout cannot exceed 300 seconds (5 minutes)"
        )

    return timeout_int


def validate_retry_count(retries: Any) -> int:
    """
    Validate retry count value.

    Args:
        retries: Retry count to validate

    Returns:
        Validated retry count as integer

    Raises:
        TadReamkValidationError: If retry count is invalid
    """
    if retries is None:
        raise TadReamkValidationError("Retry count cannot be None")

    try:
        retries_int = int(retries)
    except (ValueError, TypeError) as exc:
        raise TadReamkValidationError("Retry count must be a number") from exc

    if retries_int < 0:
        raise TadReamkValidationError("Retry count cannot be negative")

    if retries_int > 10:
        raise TadReamkValidationError(
            "Retry count cannot exceed 10"
        )

    return retries_int


def validate_string_length(
    value: Any,
    min_length: int = 0,
    max_length: Optional[int] = None,
    field_name: str = "value"
) -> str:
    """
    Validate string length constraints.

    Args:
        value: String value to validate
        min_length: Minimum allowed length
        max_length: Maximum allowed length (None for no limit)
        field_name: Name of the field for error messages

    Returns:
        Validated string

    Raises:
        TadReamkValidationError: If string length is invalid
    """
    if value is None:
        raise TadReamkValidationError(f"{field_name} cannot be None")

    if not isinstance(value, str):
        raise TadReamkValidationError(f"{field_name} must be a string")

    if len(value) < min_length:
        raise TadReamkValidationError(
            f"{field_name} must be at least {min_length} characters"
        )

    if max_length is not None and len(value) > max_length:
        raise TadReamkValidationError(
            f"{field_name} cannot exceed {max_length} characters"
        )

    return value


def validate_email(email: Any) -> str:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        Validated email address

    Raises:
        TadReamkValidationError: If email format is invalid
    """
    if not email:
        raise TadReamkValidationError("Email cannot be empty or None")

    if not isinstance(email, str):
        raise TadReamkValidationError("Email must be a string")

    email = email.strip().lower()

    # Basic email regex pattern
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(email_pattern, email):
        raise TadReamkValidationError("Invalid email address format")

    return email


def validate_dict_keys(
    data: Any,
    required_keys: Optional[list] = None,
    allowed_keys: Optional[list] = None,
    field_name: str = "data"
) -> dict:
    """
    Validate dictionary keys.

    Args:
        data: Dictionary to validate
        required_keys: List of required keys
        allowed_keys: List of allowed keys (None for no restriction)
        field_name: Name of the field for error messages

    Returns:
        Validated dictionary

    Raises:
        TadReamkValidationError: If dictionary structure is invalid
    """
    if not isinstance(data, dict):
        raise TadReamkValidationError(f"{field_name} must be a dictionary")

    # Check required keys
    if required_keys:
        missing_keys = set(required_keys) - set(data.keys())
        if missing_keys:
            raise TadReamkValidationError(
                f"{field_name} missing required keys: {missing_keys}"
            )

    # Check allowed keys
    if allowed_keys is not None:
        invalid_keys = set(data.keys()) - set(allowed_keys)
        if invalid_keys:
            raise TadReamkValidationError(
                f"{field_name} contains invalid keys: {invalid_keys}"
            )

    return data
