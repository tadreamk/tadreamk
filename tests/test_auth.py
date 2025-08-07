"""
Unit tests for TadReamk authentication.

This module contains tests for authentication handlers and related
functionality.
"""

import os
from unittest.mock import patch

import pytest

from tadreamk.auth import APIKeyAuth, BearerTokenAuth, create_auth_handler
from tadreamk.exceptions import TadReamkAuthenticationError


class TestAPIKeyAuth:
    """Test cases for API key authentication."""

    def test_api_key_auth_initialization(self):
        """Test API key auth initialization with valid key."""
        auth = APIKeyAuth("test-api-key-12345")

        assert auth.api_key == "test-api-key-12345"
        assert auth.is_valid()

    def test_api_key_auth_headers(self):
        """Test API key auth header generation."""
        auth = APIKeyAuth("test-api-key-12345")
        headers = auth.get_auth_headers()

        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer test-api-key-12345"
        assert "X-API-Key" in headers
        assert headers["X-API-Key"] == "test-api-key-12345"

    def test_api_key_auth_masked_key(self):
        """Test API key masking for security."""
        auth = APIKeyAuth("test-api-key-12345")
        masked = auth.get_masked_key()

        assert masked == "test...2345"
        assert "test-api-key-12345" not in masked

    def test_api_key_auth_short_key_masking(self):
        """Test masking of short API keys."""
        auth = APIKeyAuth("short12345")
        masked = auth.get_masked_key()

        assert masked == "shor...2345"

    def test_api_key_auth_very_short_key_masking(self):
        """Test masking of very short API keys."""
        # Create auth with valid key then manually set short key for testing masking
        auth = APIKeyAuth("test-api-key-12345")
        auth.api_key = "test1234"  # Manually set short key for masking test
        masked = auth.get_masked_key()

        assert masked == "***"

    @patch.dict(os.environ, {'TADREAMK_API_KEY': 'env-api-key-12345'})
    def test_api_key_auth_from_environment(self):
        """Test loading API key from environment."""
        auth = APIKeyAuth()

        assert auth.api_key == "env-api-key-12345"
        assert auth.is_valid()

    @patch.dict(os.environ, {'API_KEY': 'fallback-key-12345'})
    def test_api_key_auth_from_fallback_env(self):
        """Test loading API key from fallback environment variable."""
        # Clear the primary env var
        with patch.dict(os.environ, {}, clear=True):
            os.environ['API_KEY'] = 'fallback-key-12345'
            auth = APIKeyAuth()

            assert auth.api_key == "fallback-key-12345"

    def test_api_key_auth_no_key_fails(self):
        """Test that initialization fails without API key."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(TadReamkAuthenticationError):
                APIKeyAuth()

    def test_api_key_auth_empty_key_fails(self):
        """Test that initialization fails with empty API key."""
        with pytest.raises(TadReamkAuthenticationError):
            APIKeyAuth("")

    def test_api_key_auth_whitespace_key_fails(self):
        """Test that initialization fails with whitespace-only API key."""
        with pytest.raises(TadReamkAuthenticationError):
            APIKeyAuth("   ")

    def test_api_key_auth_short_key_fails(self):
        """Test that initialization fails with too short API key."""
        with pytest.raises(TadReamkAuthenticationError):
            APIKeyAuth("short")

    def test_api_key_auth_non_string_fails(self):
        """Test that initialization fails with non-string API key."""
        with pytest.raises(TadReamkAuthenticationError):
            APIKeyAuth(12345)

    def test_api_key_auth_none_fails(self):
        """Test that initialization fails with None API key."""
        with pytest.raises(TadReamkAuthenticationError):
            APIKeyAuth(None)

    def test_api_key_auth_validation(self):
        """Test API key validation logic."""
        # Valid key
        auth = APIKeyAuth("valid-api-key-12345")
        assert auth.is_valid()

        # Manually invalidate for testing
        auth.api_key = "short"
        assert not auth.is_valid()


class TestBearerTokenAuth:
    """Test cases for Bearer token authentication."""

    def test_bearer_token_auth_initialization(self):
        """Test Bearer token auth initialization."""
        auth = BearerTokenAuth("bearer-token-12345")

        assert auth.token == "bearer-token-12345"
        assert auth.is_valid()

    def test_bearer_token_auth_headers(self):
        """Test Bearer token auth header generation."""
        auth = BearerTokenAuth("bearer-token-12345")
        headers = auth.get_auth_headers()

        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer bearer-token-12345"

    def test_bearer_token_auth_empty_token_fails(self):
        """Test that initialization fails with empty token."""
        with pytest.raises(TadReamkAuthenticationError):
            BearerTokenAuth("")

    def test_bearer_token_auth_whitespace_token_fails(self):
        """Test that initialization fails with whitespace-only token."""
        with pytest.raises(TadReamkAuthenticationError):
            BearerTokenAuth("   ")

    def test_bearer_token_auth_none_token_fails(self):
        """Test that initialization fails with None token."""
        with pytest.raises(TadReamkAuthenticationError):
            BearerTokenAuth(None)

    def test_bearer_token_auth_non_string_fails(self):
        """Test that initialization fails with non-string token."""
        with pytest.raises(TadReamkAuthenticationError):
            BearerTokenAuth(12345)

    def test_bearer_token_auth_strips_whitespace(self):
        """Test that token whitespace is stripped."""
        auth = BearerTokenAuth("  bearer-token-12345  ")

        assert auth.token == "bearer-token-12345"


class TestCreateAuthHandler:
    """Test cases for auth handler factory function."""

    def test_create_auth_handler_with_api_key(self):
        """Test creating auth handler with API key."""
        auth = create_auth_handler(api_key="test-api-key-12345")

        assert isinstance(auth, APIKeyAuth)
        assert auth.api_key == "test-api-key-12345"

    def test_create_auth_handler_with_token(self):
        """Test creating auth handler with Bearer token."""
        auth = create_auth_handler(token="bearer-token-12345")

        assert isinstance(auth, BearerTokenAuth)
        assert auth.token == "bearer-token-12345"

    def test_create_auth_handler_priority(self):
        """Test that API key takes priority over token."""
        auth = create_auth_handler(
            api_key="test-api-key-12345",
            token="bearer-token-12345"
        )

        assert isinstance(auth, APIKeyAuth)
        assert auth.api_key == "test-api-key-12345"

    @patch.dict(os.environ, {'TADREAMK_API_KEY': 'env-api-key-12345'})
    def test_create_auth_handler_from_environment(self):
        """Test creating auth handler from environment."""
        auth = create_auth_handler()

        assert isinstance(auth, APIKeyAuth)
        assert auth.api_key == "env-api-key-12345"

    def test_create_auth_handler_no_credentials_fails(self):
        """Test that factory fails without credentials."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(TadReamkAuthenticationError):
                create_auth_handler()


class TestAuthenticationIntegration:
    """Integration tests for authentication."""

    def test_auth_handler_workflow(self):
        """Test complete authentication workflow."""
        # Create auth handler
        auth = APIKeyAuth("test-api-key-12345")

        # Validate
        assert auth.is_valid()

        # Get headers
        headers = auth.get_auth_headers()
        assert "Authorization" in headers
        assert "X-API-Key" in headers

        # Get masked key for logging
        masked = auth.get_masked_key()
        assert "test-api-key-12345" not in masked

    def test_auth_error_handling(self):
        """Test authentication error handling."""
        # Test various invalid inputs
        invalid_inputs = [None, "", "   ", "short", 12345, [], {}]

        for invalid_input in invalid_inputs:
            with pytest.raises(TadReamkAuthenticationError):
                APIKeyAuth(invalid_input)
