"""
Unit tests for TadReamk client.

This module contains tests for the main TadReamk client class and its
core functionality.
"""

import os
from unittest.mock import Mock, patch

import pytest

from tadreamk import TadReamk, TadReamkConfig
from tadreamk.exceptions import TadReamkConfigurationError, TadReamkError


class TestTadReamkClient:
    """Test cases for TadReamk client."""

    def test_client_initialization_with_api_key(self):
        """Test client initialization with direct API key."""
        client = TadReamk(api_key="test-api-key-12345")

        assert client.config.api_key == "test-api-key-12345"
        assert client.config.base_url == "https://api.tadreamk.com"
        assert client.auth_handler is not None
        assert client.http_client is not None

    @patch.dict(os.environ, {'TADREAMK_API_KEY': 'env-api-key-12345'})
    def test_client_initialization_from_environment(self):
        """Test client initialization from environment variables."""
        client = TadReamk()

        assert client.config.api_key == "env-api-key-12345"
        assert client.auth_handler is not None

    def test_client_initialization_with_config(self):
        """Test client initialization with custom configuration."""
        config = TadReamkConfig(
            api_key="config-api-key-12345",
            base_url="https://custom.api.com",
            timeout=60
        )
        client = TadReamk(config=config)

        assert client.config.api_key == "config-api-key-12345"
        assert client.config.base_url == "https://custom.api.com"
        assert client.config.timeout == 60

    def test_client_initialization_without_api_key_fails(self):
        """Test that client initialization fails without API key."""
        with pytest.raises(TadReamkConfigurationError):
            TadReamk()

    def test_client_initialization_with_invalid_api_key_fails(self):
        """Test that client initialization fails with invalid API key."""
        with pytest.raises(TadReamkConfigurationError):
            TadReamk(api_key="short")

    def test_client_context_manager(self):
        """Test client as context manager."""
        with TadReamk(api_key="test-api-key-12345") as client:
            assert client is not None
            assert client.config.api_key == "test-api-key-12345"

    @patch('tadreamk.client.HTTPClient.get')
    def test_test_connection(self, mock_get):
        """Test connection testing functionality."""
        mock_get.return_value = {
            "version": "1.0.0",
            "response_time": 0.1
        }

        client = TadReamk(api_key="test-api-key-12345")
        result = client.test_connection()

        assert result["status"] == "connected"
        assert result["api_version"] == "1.0.0"
        mock_get.assert_called_once_with("health")

    @patch('tadreamk.client.HTTPClient.get')
    def test_test_connection_failure(self, mock_get):
        """Test connection testing with failure."""
        mock_get.side_effect = Exception("Connection failed")

        client = TadReamk(api_key="test-api-key-12345")
        result = client.test_connection()

        assert result["status"] == "failed"
        assert "Connection failed" in result["error"]

    @patch('tadreamk.client.HTTPClient.get')
    def test_get_api_info(self, mock_get):
        """Test API info retrieval."""
        mock_response = {
            "name": "TadReamk API",
            "version": "1.0.0",
            "features": ["feature1", "feature2"]
        }
        mock_get.return_value = mock_response

        client = TadReamk(api_key="test-api-key-12345")
        result = client.get_api_info()

        assert result == mock_response
        mock_get.assert_called_once_with("info")

    def test_list_services(self):
        """Test listing available services."""
        client = TadReamk(api_key="test-api-key-12345")
        services = client.list_services()

        assert isinstance(services, list)
        # Initially no services registered
        assert len(services) == 0

    def test_configure_context_manager(self):
        """Test temporary configuration changes."""
        client = TadReamk(api_key="test-api-key-12345")
        original_timeout = client.config.timeout

        with client.configure(timeout=120):
            assert client.config.timeout == 120

        # Should restore original value
        assert client.config.timeout == original_timeout

    def test_client_repr(self):
        """Test client string representation."""
        client = TadReamk(api_key="test-api-key-12345")
        repr_str = repr(client)

        assert "TadReamk" in repr_str
        assert "test...2345" in repr_str  # Masked API key
        assert "https://api.tadreamk.com" in repr_str

    def test_client_close(self):
        """Test client cleanup."""
        client = TadReamk(api_key="test-api-key-12345")

        # Mock the HTTP client close method
        client.http_client.close = Mock()

        client.close()
        client.http_client.close.assert_called_once()


class TestTadReamkClientIntegration:
    """Integration tests for TadReamk client."""

    @pytest.mark.integration
    @patch('tadreamk.client.HTTPClient')
    def test_full_client_workflow(self, mock_http_client):
        """Test complete client workflow."""
        # Mock HTTP client responses
        mock_client_instance = Mock()
        mock_http_client.return_value = mock_client_instance

        mock_client_instance.get.side_effect = [
            {"version": "1.0.0", "status": "healthy"},  # health check
            {"name": "TadReamk API", "version": "1.0.0"}  # API info
        ]

        # Initialize client
        client = TadReamk(api_key="test-api-key-12345")

        # Test connection
        health_result = client.test_connection()
        assert health_result["status"] == "connected"

        # Get API info
        api_info = client.get_api_info()
        assert api_info["name"] == "TadReamk API"

        # Clean up
        client.close()

    @pytest.mark.integration
    def test_error_handling_workflow(self):
        """Test error handling in client workflow."""
        client = TadReamk(api_key="test-api-key-12345")

        # Mock HTTP client to raise an exception
        client.http_client.get = Mock(side_effect=Exception("API Error"))

        # Test that errors are handled gracefully
        with pytest.raises(TadReamkError):
            client.get_api_info()


class TestClientConfiguration:
    """Test client configuration scenarios."""

    def test_configuration_priority(self):
        """Test configuration parameter priority."""
        # Environment variable
        with patch.dict(os.environ, {'TADREAMK_API_KEY': 'env-key'}):
            # Direct parameter should override environment
            client = TadReamk(api_key="direct-key")
            assert client.config.api_key == "direct-key"

    def test_additional_config_parameters(self):
        """Test passing additional configuration parameters."""
        client = TadReamk(
            api_key="test-api-key-12345",
            timeout=90,
            max_retries=5,
            base_url="https://custom.api.com"
        )

        assert client.config.timeout == 90
        assert client.config.max_retries == 5
        assert client.config.base_url == "https://custom.api.com"

    def test_invalid_config_parameter_warning(self, caplog):
        """Test warning for invalid configuration parameters."""
        client = TadReamk(
            api_key="test-api-key-12345",
            invalid_parameter="value"
        )

        # Should log a warning but not fail
        assert client.config.api_key == "test-api-key-12345"

        # Check that a warning was logged
        assert "Unknown configuration parameter: invalid_parameter" in caplog.text
