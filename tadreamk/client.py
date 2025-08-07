"""
Main TadReamk SDK client.

This module provides the primary interface for interacting with TadReamk
services through a unified client class.
"""

import logging
from typing import Optional, Dict, Any, Type
from contextlib import contextmanager

from .config import TadReamkConfig
from .auth import AuthHandler, create_auth_handler
from .utils.http import HTTPClient
from .exceptions import TadReamkError, TadReamkConfigurationError
from .services.base import BaseService


logger = logging.getLogger(__name__)


class TadReamk:
    """
    Main TadReamk SDK client.

    This is the primary interface for accessing TadReamk services. It handles
    configuration, authentication, and service instantiation.

    Example:
        ```python
        import tadreamk

        # Using API key directly
        client = tadreamk.TadReamk(api_key="your-api-key")

        # Using environment variables
        client = tadreamk.TadReamk()  # Loads from TADREAMK_API_KEY

        # With custom configuration
        config = tadreamk.TadReamkConfig(
            api_key="your-api-key",
            base_url="https://custom.api.tadreamk.com",
            timeout=60
        )
        client = tadreamk.TadReamk(config=config)
        ```
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[TadReamkConfig] = None,
        **kwargs: Any
    ) -> None:
        """
        Initialize TadReamk client.

        Args:
            api_key: API key for authentication. If not provided, attempts
                    to load from environment variables.
            config: Custom configuration object. If not provided, creates
                   default configuration.
            **kwargs: Additional configuration parameters passed to
                     TadReamkConfig if config is not provided.

        Raises:
            TadReamkConfigurationError: If configuration is invalid
            TadReamkError: If client initialization fails
        """
        # Set up logging if requested
        self._setup_logging()

        # Initialize configuration
        self.config = self._initialize_config(api_key, config, **kwargs)

        # Initialize authentication
        self.auth_handler = self._initialize_auth()

        # Initialize HTTP client
        self.http_client = HTTPClient(self.config, self.auth_handler)

        # Initialize services
        self._services: Dict[str, BaseService] = {}
        self._initialize_services()

        logger.info("TadReamk client initialized successfully")

    def _setup_logging(self) -> None:
        """
        Set up logging configuration.
        """
        # Only set up if not already configured
        if not logging.getLogger().handlers:
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )

    def _initialize_config(
        self,
        api_key: Optional[str],
        config: Optional[TadReamkConfig],
        **kwargs: Any
    ) -> TadReamkConfig:
        """
        Initialize configuration.

        Args:
            api_key: API key override
            config: Custom configuration
            **kwargs: Additional configuration parameters

        Returns:
            Initialized configuration object
        """
        if config is not None:
            # Use provided config but override API key if specified
            if api_key is not None:
                config.api_key = api_key
            return config

        # Create new configuration
        try:
            # Create config with API key first
            config_kwargs = {}
            if api_key is not None:
                config_kwargs['api_key'] = api_key

            # Apply any additional kwargs that are valid config parameters
            for key, value in kwargs.items():
                if hasattr(TadReamkConfig, key):
                    config_kwargs[key] = value
                else:
                    logger.warning(f"Unknown configuration parameter: {key}")

            # Create configuration with all parameters
            config = TadReamkConfig(**config_kwargs)

            return config

        except Exception as e:
            raise TadReamkConfigurationError(
                f"Failed to initialize configuration: {e}"
            ) from e

    def _initialize_auth(self) -> AuthHandler:
        """
        Initialize authentication handler.

        Returns:
            Configured authentication handler
        """
        try:
            return create_auth_handler(api_key=self.config.api_key)
        except Exception as e:
            raise TadReamkConfigurationError(
                f"Failed to initialize authentication: {e}"
            ) from e

    def _initialize_services(self) -> None:
        """
        Initialize and register available services.

        This method can be extended to add new services as they are
        implemented.
        """
        # Note: Services will be added here as they are implemented
        # Example:
        # from .services.example import ExampleService
        # self._services['example'] = ExampleService(self.http_client)

        logger.debug(f"Initialized {len(self._services)} services")

    def _register_service(self, name: str, service_class: Type[BaseService]) -> None:
        """
        Register a new service.

        Args:
            name: Service name for access
            service_class: Service class to instantiate
        """
        try:
            service = service_class(self.http_client)
            self._services[name] = service

            # Make service available as attribute
            setattr(self, name, service)

            logger.debug(f"Registered service: {name}")

        except Exception as e:
            logger.error(f"Failed to register service {name}: {e}")
            raise TadReamkError(f"Service registration failed: {e}") from e

    def get_service(self, name: str) -> BaseService:
        """
        Get a service by name.

        Args:
            name: Service name

        Returns:
            Service instance

        Raises:
            TadReamkError: If service is not found
        """
        if name not in self._services:
            raise TadReamkError(f"Service '{name}' not found")

        return self._services[name]

    def list_services(self) -> list:
        """
        List available services.

        Returns:
            List of available service names
        """
        return list(self._services.keys())

    @contextmanager
    def configure(self, **kwargs: Any):
        """
        Temporarily modify configuration.

        Args:
            **kwargs: Configuration parameters to override

        Example:
            ```python
            with client.configure(timeout=60):
                # API calls will use 60-second timeout
                result = client.some_service.some_method()
            ```
        """
        # Store original values
        original_values = {}

        try:
            # Apply temporary configuration
            for key, value in kwargs.items():
                if hasattr(self.config, key):
                    original_values[key] = getattr(self.config, key)
                    setattr(self.config, key, value)
                else:
                    logger.warning(f"Unknown configuration parameter: {key}")

            yield self

        finally:
            # Restore original values
            for key, value in original_values.items():
                setattr(self.config, key, value)

    def test_connection(self) -> Dict[str, Any]:
        """
        Test the connection to TadReamk API.

        Returns:
            Dictionary with connection test results

        Raises:
            TadReamkError: If connection test fails
        """
        try:
            # Make a simple API call to test connectivity
            # This would typically be a health check or status endpoint
            response = self.http_client.get("health")

            return {
                "status": "connected",
                "api_version": response.get("version", "unknown"),
                "response_time": response.get("response_time"),
                "message": "Connection successful"
            }

        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "message": "Connection test failed"
            }

    def get_api_info(self) -> Dict[str, Any]:
        """
        Get API information and capabilities.

        Returns:
            Dictionary with API information
        """
        try:
            response = self.http_client.get("info")
            return response
        except Exception as e:
            logger.error(f"Failed to get API info: {e}")
            raise TadReamkError(f"Failed to get API info: {e}") from e

    def close(self) -> None:
        """
        Close the client and clean up resources.

        This method should be called when the client is no longer needed
        to properly clean up HTTP connections and other resources.
        """
        try:
            if self.http_client:
                self.http_client.close()

            # Close any service-specific resources
            for service in self._services.values():
                if hasattr(service, 'close'):
                    service.close()

            logger.info("TadReamk client closed successfully")

        except Exception as e:
            logger.error(f"Error closing client: {e}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    def __repr__(self) -> str:
        """String representation of the client."""
        masked_key = self.auth_handler.get_masked_key() if hasattr(
            self.auth_handler, 'get_masked_key'
        ) else "***"

        return (
            f"TadReamk(api_key={masked_key}, "
            f"base_url={self.config.base_url}, "
            f"services={len(self._services)})"
        )
