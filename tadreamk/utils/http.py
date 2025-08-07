"""
HTTP client utilities for TadReamk SDK.

This module provides a robust HTTP client with retry logic, rate limiting,
and comprehensive error handling for API requests.
"""

import json
import time
import logging
from typing import Dict, Any, Optional
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

from ..config import TadReamkConfig
from ..auth import AuthHandler
from ..exceptions import (
    TadReamkAPIError,
    TadReamkConnectionError,
    TadReamkRateLimitError,
    TadReamkServerError,
    TadReamkClientError,
    TadReamkTimeoutError,
)


logger = logging.getLogger(__name__)


class HTTPClient:
    """
    HTTP client for making requests to TadReamk API.

    This client handles authentication, retries, rate limiting, and
    error handling for all API requests.
    """

    def __init__(
        self,
        config: TadReamkConfig,
        auth_handler: AuthHandler
    ) -> None:
        """
        Initialize HTTP client.

        Args:
            config: Configuration settings
            auth_handler: Authentication handler
        """
        self.config = config
        self.auth_handler = auth_handler
        self._session = self._create_session()
        self._last_request_time = 0.0
        self._request_count = 0
        self._minute_start = time.time()

    def _create_session(self) -> requests.Session:
        """
        Create and configure HTTP session.

        Returns:
            Configured requests session
        """
        session = requests.Session()

        # Configure retries
        retry_strategy = Retry(
            total=self.config.max_retries,
            backoff_factor=self.config.retry_backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        # Set default headers
        session.headers.update({
            "User-Agent": self.config.user_agent,
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

        # Add custom headers
        session.headers.update(self.config.additional_headers)

        # Add authentication headers
        session.headers.update(self.auth_handler.get_auth_headers())

        # SSL configuration
        session.verify = self.config.verify_ssl
        if self.config.ssl_cert_path:
            session.cert = self.config.ssl_cert_path

        return session

    def _handle_rate_limiting(self) -> None:
        """
        Handle rate limiting by enforcing request limits.

        Raises:
            TadReamkRateLimitError: If rate limit is exceeded
        """
        if not self.config.rate_limit_enabled:
            return

        current_time = time.time()

        # Reset counter if a minute has passed
        if current_time - self._minute_start >= 60:
            self._request_count = 0
            self._minute_start = current_time

        # Check if we've exceeded the rate limit
        if self._request_count >= self.config.max_requests_per_minute:
            wait_time = 60 - (current_time - self._minute_start)
            raise TadReamkRateLimitError(
                f"Rate limit exceeded. Please wait {wait_time:.1f} seconds.",
                retry_after=int(wait_time) + 1
            )

        self._request_count += 1

    def _log_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Any] = None
    ) -> None:
        """
        Log request details if logging is enabled.

        Args:
            method: HTTP method
            url: Request URL
            headers: Request headers
            data: Request data
        """
        if not self.config.log_requests:
            return

        # Mask sensitive headers
        safe_headers = {}
        if headers:
            for key, value in headers.items():
                if key.lower() in ("authorization", "x-api-key"):
                    safe_headers[key] = "***"
                else:
                    safe_headers[key] = value

        logger.info(
            f"Request: {method} {url}",
            extra={
                "method": method,
                "url": url,
                "headers": safe_headers,
                "has_data": bool(data),
            }
        )

    def _log_response(
        self,
        response: requests.Response,
        response_time: float
    ) -> None:
        """
        Log response details if logging is enabled.

        Args:
            response: HTTP response
            response_time: Response time in seconds
        """
        if not self.config.log_responses:
            return

        logger.info(
            f"Response: {response.status_code} ({response_time:.3f}s)",
            extra={
                "status_code": response.status_code,
                "response_time": response_time,
                "content_length": len(response.content),
            }
        )

    def _handle_response_errors(self, response: requests.Response) -> None:
        """
        Handle HTTP response errors and raise appropriate exceptions.

        Args:
            response: HTTP response to check

        Raises:
            TadReamkAPIError: For various API error conditions
        """
        if response.status_code < 400:
            return

        # Try to parse error response
        try:
            error_data = response.json()
            error_message = error_data.get("message", "Unknown error")
        except (json.JSONDecodeError, ValueError):
            error_message = response.text or f"HTTP {response.status_code}"

        # Rate limiting
        if response.status_code == 429:
            retry_after = None
            if "Retry-After" in response.headers:
                try:
                    retry_after = int(response.headers["Retry-After"])
                except (ValueError, TypeError):
                    pass

            raise TadReamkRateLimitError(
                error_message,
                retry_after=retry_after,
                status_code=response.status_code,
                response_data=error_data if 'error_data' in locals() else None
            )

        # Client errors (4xx)
        if 400 <= response.status_code < 500:
            raise TadReamkClientError(
                error_message,
                status_code=response.status_code,
                response_data=error_data if 'error_data' in locals() else None
            )

        # Server errors (5xx)
        if response.status_code >= 500:
            raise TadReamkServerError(
                error_message,
                status_code=response.status_code,
                response_data=error_data if 'error_data' in locals() else None
            )

    def request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Make HTTP request to TadReamk API.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint (relative to base URL)
            data: Request body data
            params: URL query parameters
            headers: Additional headers
            timeout: Request timeout in seconds

        Returns:
            Parsed JSON response data

        Raises:
            TadReamkConnectionError: For connection-related errors
            TadReamkTimeoutError: For timeout errors
            TadReamkAPIError: For API-related errors
        """
        # Handle rate limiting
        self._handle_rate_limiting()

        # Construct full URL
        url = urljoin(self.config.api_url + "/", endpoint.lstrip("/"))

        # Prepare request
        request_timeout = timeout or self.config.timeout
        request_headers = headers.copy() if headers else {}

        # Log request
        self._log_request(method, url, request_headers, data)

        try:
            start_time = time.time()

            response = self._session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                headers=request_headers,
                timeout=request_timeout,
            )

            response_time = time.time() - start_time

            # Log response
            self._log_response(response, response_time)

            # Handle errors
            self._handle_response_errors(response)

            # Parse and return response
            try:
                return response.json()
            except (json.JSONDecodeError, ValueError) as exc:
                # Return empty dict for successful responses with no content
                if response.status_code == 204:
                    return {}
                raise TadReamkAPIError(
                    f"Invalid JSON response: {response.text}",
                    status_code=response.status_code
                ) from exc

        except requests.exceptions.Timeout as e:
            raise TadReamkTimeoutError(
                f"Request timed out after {request_timeout} seconds"
            ) from e

        except requests.exceptions.ConnectionError as e:
            raise TadReamkConnectionError(
                f"Connection error: {str(e)}"
            ) from e

        except requests.exceptions.RequestException as e:
            raise TadReamkAPIError(
                f"Request failed: {str(e)}"
            ) from e

    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make GET request.

        Args:
            endpoint: API endpoint
            params: URL query parameters
            **kwargs: Additional arguments for request()

        Returns:
            Parsed JSON response data
        """
        return self.request("GET", endpoint, params=params, **kwargs)

    def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make POST request.

        Args:
            endpoint: API endpoint
            data: Request body data
            **kwargs: Additional arguments for request()

        Returns:
            Parsed JSON response data
        """
        return self.request("POST", endpoint, data=data, **kwargs)

    def put(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make PUT request.

        Args:
            endpoint: API endpoint
            data: Request body data
            **kwargs: Additional arguments for request()

        Returns:
            Parsed JSON response data
        """
        return self.request("PUT", endpoint, data=data, **kwargs)

    def delete(
        self,
        endpoint: str,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make DELETE request.

        Args:
            endpoint: API endpoint
            **kwargs: Additional arguments for request()

        Returns:
            Parsed JSON response data
        """
        return self.request("DELETE", endpoint, **kwargs)

    def close(self) -> None:
        """
        Close the HTTP session and clean up resources.
        """
        if self._session:
            self._session.close()
