"""
TadReamk Python SDK.

This package provides a Python interface for the TadReamk API services,
offering easy-to-use classes and methods for authentication, configuration,
and API interactions.

Example:
    Basic usage with API key:

    ```python
    import tadreamk

    # Initialize client with API key
    client = tadreamk.TadReamk(api_key="your-api-key")

    # Test connection
    status = client.test_connection()
    print(f"Connection status: {status['status']}")

    # Get API information
    info = client.get_api_info()
    print(f"API version: {info['version']}")
    ```

    Using environment variables:

    ```python
    import os
    import tadreamk

    # Set environment variable
    os.environ['TADREAMK_API_KEY'] = 'your-api-key'

    # Client will automatically load from environment
    client = tadreamk.TadReamk()
    ```

    With custom configuration:

    ```python
    import tadreamk

    config = tadreamk.TadReamkConfig(
        api_key="your-api-key",
        base_url="https://custom.api.tadreamk.com",
        timeout=60,
        max_retries=5
    )

    client = tadreamk.TadReamk(config=config)
    ```

    Context manager usage:

    ```python
    import tadreamk

    with tadreamk.TadReamk(api_key="your-api-key") as client:
        result = client.test_connection()
        # Client is automatically closed when exiting context
    ```
"""

import logging

# Import main classes and functions
from .client import TadReamk
from .config import TadReamkConfig, load_config_from_env
from .auth import APIKeyAuth, BearerTokenAuth, create_auth_handler

# Import exception classes
from .exceptions import (
    TadReamkError,
    TadReamkAPIError,
    TadReamkAuthenticationError,
    TadReamkValidationError,
    TadReamkConnectionError,
    TadReamkRateLimitError,
    TadReamkServerError,
    TadReamkClientError,
    TadReamkConfigurationError,
    TadReamkTimeoutError,
)

# Import models
from .models import (
    BaseModel,
    BaseResponse,
    APIResponse,
    ErrorResponse,
    HealthResponse,
    InfoResponse,
)

# Import utilities
from .utils import HTTPClient, validate_api_key, validate_url

# Import services
from .services import BaseService

# Package metadata
__version__ = "0.1.0"
__author__ = "TadReamk Team"
__email__ = "support@tadreamk.com"
__description__ = "Python SDK for TadReamk API services"
__url__ = "https://github.com/tadreamk/tadreamk-python"

# Public API
__all__ = [
    # Main client
    "TadReamk",

    # Configuration
    "TadReamkConfig",
    "load_config_from_env",

    # Authentication
    "APIKeyAuth",
    "BearerTokenAuth",
    "create_auth_handler",

    # Exceptions
    "TadReamkError",
    "TadReamkAPIError",
    "TadReamkAuthenticationError",
    "TadReamkValidationError",
    "TadReamkConnectionError",
    "TadReamkRateLimitError",
    "TadReamkServerError",
    "TadReamkClientError",
    "TadReamkConfigurationError",
    "TadReamkTimeoutError",

    # Models
    "BaseModel",
    "BaseResponse",
    "APIResponse",
    "ErrorResponse",
    "HealthResponse",
    "InfoResponse",

    # Utilities
    "HTTPClient",
    "validate_api_key",
    "validate_url",

    # Services
    "BaseService",

    # Package info
    "__version__",
]


def get_version() -> str:
    """
    Get the current version of the TadReamk SDK.

    Returns:
        Version string
    """
    return __version__


def get_user_agent() -> str:
    """
    Get the user agent string for HTTP requests.

    Returns:
        User agent string
    """
    return f"tadreamk-python/{__version__}"


# Set up package-level logging

# Create package logger
_logger = logging.getLogger(__name__)

# Add null handler to prevent logging errors if user doesn't configure logging
_logger.addHandler(logging.NullHandler())

# Don't propagate to root logger by default
_logger.propagate = False
