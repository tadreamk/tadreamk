"""
TadReamk SDK authentication handling.

This module provides authentication mechanisms for the TadReamk API,
including API key management and request signing.
"""

import os
from typing import Dict, Optional
from abc import ABC, abstractmethod

from .exceptions import TadReamkAuthenticationError


class AuthHandler(ABC):
    """
    Abstract base class for authentication handlers.

    This defines the interface that all authentication mechanisms must
    implement.
    """

    @abstractmethod
    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers for API requests.

        Returns:
            Dictionary of headers to include in requests

        Raises:
            TadReamkAuthenticationError: If authentication fails
        """

    @abstractmethod
    def is_valid(self) -> bool:
        """
        Check if the authentication credentials are valid.

        Returns:
            True if credentials are valid, False otherwise
        """


class APIKeyAuth(AuthHandler):
    """
    API key-based authentication handler.

    This handler manages API key authentication for TadReamk services.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        """
        Initialize API key authentication.

        Args:
            api_key: The API key to use. If None, attempts to load from
                    environment variables.

        Raises:
            TadReamkAuthenticationError: If no API key is provided or found
        """
        self.api_key = api_key or self._load_from_environment()

        if not self.api_key:
            raise TadReamkAuthenticationError(
                "No API key provided. Set TADREAMK_API_KEY environment "
                "variable or provide api_key parameter."
            )

        self._validate_api_key()

    def _load_from_environment(self) -> Optional[str]:
        """
        Load API key from environment variables.

        Returns:
            API key from environment or None if not found
        """
        # Try different common environment variable names
        env_vars = [
            "TADREAMK_API_KEY",
            "TADREAMK_KEY",
            "API_KEY"
        ]

        for env_var in env_vars:
            api_key = os.getenv(env_var)
            if api_key:
                return api_key.strip()

        return None

    def _validate_api_key(self) -> None:
        """
        Validate the API key format.

        Raises:
            TadReamkAuthenticationError: If API key format is invalid
        """
        if not isinstance(self.api_key, str):
            raise TadReamkAuthenticationError(
                "API key must be a string"
            )

        if len(self.api_key.strip()) == 0:
            raise TadReamkAuthenticationError(
                "API key cannot be empty"
            )

        # Basic format validation (adjust based on actual API key format)
        if len(self.api_key) < 10:
            raise TadReamkAuthenticationError(
                "API key appears to be too short"
            )

        # Check for common mistakes
        if self.api_key.startswith(('sk-', 'pk-', 'test_', 'live_')):
            # These prefixes might be from other services
            pass  # Allow for now, but could add warnings

    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers for API requests.

        Returns:
            Dictionary containing the API key header
        """
        return {
            "Authorization": f"Bearer {self.api_key}",
            "X-API-Key": self.api_key,  # Alternative header format
        }

    def is_valid(self) -> bool:
        """
        Check if the API key is valid.

        Returns:
            True if API key exists and has valid format
        """
        try:
            self._validate_api_key()
            return True
        except TadReamkAuthenticationError:
            return False

    def get_masked_key(self) -> str:
        """
        Get a masked version of the API key for logging/display.

        Returns:
            API key with most characters masked
        """
        if not self.api_key:
            return "None"

        if len(self.api_key) <= 8:
            return "***"

        return f"{self.api_key[:4]}...{self.api_key[-4:]}"


class BearerTokenAuth(AuthHandler):
    """
    Bearer token-based authentication handler.

    This handler manages Bearer token authentication, which might be used
    for OAuth or JWT-based authentication flows.
    """

    def __init__(self, token: str) -> None:
        """
        Initialize Bearer token authentication.

        Args:
            token: The bearer token to use

        Raises:
            TadReamkAuthenticationError: If token is invalid
        """
        if not token or not isinstance(token, str):
            raise TadReamkAuthenticationError(
                "Bearer token must be a non-empty string"
            )

        self.token = token.strip()

        if not self.token:
            raise TadReamkAuthenticationError(
                "Bearer token cannot be empty"
            )

    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers for API requests.

        Returns:
            Dictionary containing the Bearer token header
        """
        return {
            "Authorization": f"Bearer {self.token}"
        }

    def is_valid(self) -> bool:
        """
        Check if the bearer token is valid.

        Returns:
            True if token exists and has valid format
        """
        return bool(self.token and isinstance(self.token, str))


def create_auth_handler(
    api_key: Optional[str] = None,
    token: Optional[str] = None
) -> AuthHandler:
    """
    Factory function to create appropriate authentication handler.

    Args:
        api_key: API key for API key authentication
        token: Bearer token for token authentication

    Returns:
        Appropriate AuthHandler instance

    Raises:
        TadReamkAuthenticationError: If no valid authentication method
                                   is provided
    """
    if api_key:
        return APIKeyAuth(api_key)
    if token:
        return BearerTokenAuth(token)

    # Try to create API key auth from environment
    try:
        return APIKeyAuth()
    except TadReamkAuthenticationError as exc:
        raise TadReamkAuthenticationError(
            "No authentication credentials provided. Please provide "
            "an API key or set TADREAMK_API_KEY environment variable."
        ) from exc
