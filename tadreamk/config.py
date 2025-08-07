"""
TadReamk SDK configuration management.

This module handles configuration loading from environment variables,
configuration files, and direct initialization.
"""

import os
from typing import Optional, Dict, Any
from dataclasses import dataclass, field

from dotenv import load_dotenv

from .exceptions import TadReamkConfigurationError


@dataclass
class TadReamkConfig:  # pylint: disable=too-many-instance-attributes
    """
    Configuration class for TadReamk SDK.

    This class manages all configuration settings including API keys,
    base URLs, timeouts, and other client settings.
    """

    # Authentication
    api_key: Optional[str] = None

    # API Configuration
    base_url: str = "http://192.168.1.100:8080"  # Single server for dev and prod
    api_version: str = "v1"

    # Request Configuration
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    retry_backoff_factor: float = 2.0

    # Rate Limiting
    rate_limit_enabled: bool = True
    max_requests_per_minute: int = 60

    # Logging
    enable_logging: bool = False
    log_level: str = "INFO"
    log_requests: bool = False
    log_responses: bool = False

    # SSL/TLS
    verify_ssl: bool = False  # Disabled for HTTP server
    ssl_cert_path: Optional[str] = None

    # Headers
    user_agent: str = "tadreamk-python/0.1.0"
    additional_headers: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """
        Post-initialization validation and setup.

        Raises:
            TadReamkConfigurationError: If required configuration is missing
                or invalid
        """
        # Load from environment if not explicitly set
        if self.api_key is None:
            env_api_key = os.getenv("TADREAMK_API_KEY")
            if env_api_key:
                self.api_key = env_api_key

        # Load other settings from environment with defaults
        self.base_url = self._get_env_var(
            "TADREAMK_BASE_URL",
            default=self.base_url
        )
        self.api_version = self._get_env_var(
            "TADREAMK_API_VERSION",
            default=self.api_version
        )

        # Convert string environment variables to appropriate types
        self.timeout = int(self._get_env_var(
            "TADREAMK_TIMEOUT",
            default=str(self.timeout)
        ))
        self.max_retries = int(self._get_env_var(
            "TADREAMK_MAX_RETRIES",
            default=str(self.max_retries)
        ))
        self.verify_ssl = self._get_env_bool(
            "TADREAMK_VERIFY_SSL",
            default=self.verify_ssl
        )

        # Validate configuration
        self._validate()

    def _get_env_var(self, key: str, default: Optional[str] = None) -> str:
        """
        Get environment variable with optional default.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value or default
        """
        value = os.getenv(key, default)
        if value is None and default is None:
            raise TadReamkConfigurationError(
                f"Required environment variable {key} not found"
            )
        return value or default

    def _get_env_bool(self, key: str, default: bool) -> bool:
        """
        Get boolean environment variable.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Boolean value from environment or default
        """
        value = os.getenv(key)
        if value is None:
            return default
        return value.lower() in ("true", "1", "yes", "on")

    def _validate(self) -> None:
        """
        Validate configuration settings.

        Raises:
            TadReamkConfigurationError: If configuration is invalid
        """
        if not self.api_key:
            raise TadReamkConfigurationError(
                "API key is required. Set TADREAMK_API_KEY environment "
                "variable or provide api_key parameter."
            )

        if not self.base_url:
            raise TadReamkConfigurationError("Base URL cannot be empty")

        if self.timeout <= 0:
            raise TadReamkConfigurationError("Timeout must be positive")

        if self.max_retries < 0:
            raise TadReamkConfigurationError(
                "Max retries cannot be negative"
            )

        if self.retry_delay < 0:
            raise TadReamkConfigurationError(
                "Retry delay cannot be negative"
            )

        if self.retry_backoff_factor < 1:
            raise TadReamkConfigurationError(
                "Retry backoff factor must be >= 1"
            )

    @property
    def api_url(self) -> str:
        """
        Get the full API URL.

        Returns:
            Complete API URL with base URL and version
        """
        return f"{self.base_url.rstrip('/')}/{self.api_version}"

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.

        Returns:
            Dictionary representation of configuration
        """
        return {
            "api_key": "***" if self.api_key else None,  # Mask for security
            "base_url": self.base_url,
            "api_version": self.api_version,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "retry_delay": self.retry_delay,
            "retry_backoff_factor": self.retry_backoff_factor,
            "rate_limit_enabled": self.rate_limit_enabled,
            "max_requests_per_minute": self.max_requests_per_minute,
            "enable_logging": self.enable_logging,
            "log_level": self.log_level,
            "log_requests": self.log_requests,
            "log_responses": self.log_responses,
            "verify_ssl": self.verify_ssl,
            "ssl_cert_path": self.ssl_cert_path,
            "user_agent": self.user_agent,
            "additional_headers": self.additional_headers,
        }


def load_config_from_env(env_file: Optional[str] = None) -> TadReamkConfig:
    """
    Load configuration from environment variables and .env file.

    Args:
        env_file: Path to .env file to load. If None, loads from
                 default locations (.env, .env.local)

    Returns:
        TadReamkConfig instance with settings loaded from environment
    """
    # Load environment variables from .env file
    if env_file:
        load_dotenv(env_file)
    else:
        # Try to load from common .env file locations
        for env_path in [".env", ".env.local"]:
            if os.path.exists(env_path):
                load_dotenv(env_path)
                break

    return TadReamkConfig()
