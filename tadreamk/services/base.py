"""
Base service class for TadReamk SDK services.

This module provides the base class that all service classes inherit from,
offering common functionality for API interactions.
"""

import logging
from typing import Dict, Any, Optional, List
from abc import ABC

from ..utils.http import HTTPClient
from ..models.base import BaseResponse
from ..models.responses import APIResponse, ErrorResponse
from ..exceptions import TadReamkAPIError


logger = logging.getLogger(__name__)


class BaseService(ABC):
    """
    Base class for all TadReamk service implementations.

    This class provides common functionality that all services need,
    including HTTP client access, response handling, and error processing.
    """

    def __init__(self, http_client: HTTPClient) -> None:
        """
        Initialize base service.

        Args:
            http_client: HTTP client for making API requests
        """
        self.http_client = http_client
        self._service_name = self.__class__.__name__.replace('Service', '').lower()

    @property
    def service_name(self) -> str:
        """
        Get the service name.

        Returns:
            Service name derived from class name
        """
        return self._service_name

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make an API request with error handling.

        Args:
            method: HTTP method
            endpoint: API endpoint (relative to service)
            data: Request body data
            params: URL query parameters
            headers: Additional headers
            **kwargs: Additional arguments for HTTP client

        Returns:
            Response data dictionary

        Raises:
            TadReamkAPIError: If request fails
        """
        # Prefix endpoint with service name if not absolute
        if not endpoint.startswith('/') and not endpoint.startswith('http'):
            endpoint = f"{self._service_name}/{endpoint}"

        try:
            response = self.http_client.request(
                method=method,
                endpoint=endpoint,
                data=data,
                params=params,
                headers=headers,
                **kwargs
            )

            logger.debug(
                f"Service {self._service_name} request successful: "
                f"{method} {endpoint}"
            )

            return response

        except Exception as e:
            logger.error(
                f"Service {self._service_name} request failed: "
                f"{method} {endpoint} - {e}"
            )
            raise

    def _get(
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
            **kwargs: Additional arguments

        Returns:
            Response data dictionary
        """
        return self._make_request("GET", endpoint, params=params, **kwargs)

    def _post(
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
            **kwargs: Additional arguments

        Returns:
            Response data dictionary
        """
        return self._make_request("POST", endpoint, data=data, **kwargs)

    def _put(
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
            **kwargs: Additional arguments

        Returns:
            Response data dictionary
        """
        return self._make_request("PUT", endpoint, data=data, **kwargs)

    def _patch(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make PATCH request.

        Args:
            endpoint: API endpoint
            data: Request body data
            **kwargs: Additional arguments

        Returns:
            Response data dictionary
        """
        return self._make_request("PATCH", endpoint, data=data, **kwargs)

    def _delete(
        self,
        endpoint: str,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make DELETE request.

        Args:
            endpoint: API endpoint
            **kwargs: Additional arguments

        Returns:
            Response data dictionary
        """
        return self._make_request("DELETE", endpoint, **kwargs)

    def _parse_response(
        self,
        response_data: Dict[str, Any],
        response_class: type = APIResponse
    ) -> BaseResponse:
        """
        Parse response data into a response model.

        Args:
            response_data: Raw response data dictionary
            response_class: Response model class to use

        Returns:
            Parsed response object
        """
        try:
            return response_class.from_dict(response_data)
        except Exception as e:
            logger.error(f"Failed to parse response: {e}")
            # Return generic response on parsing failure
            return APIResponse(
                success=False,
                message=f"Failed to parse response: {e}",
                data=response_data
            )

    def _handle_error_response(
        self,
        response_data: Dict[str, Any]
    ) -> ErrorResponse:
        """
        Handle and parse error responses.

        Args:
            response_data: Raw error response data

        Returns:
            Parsed error response object
        """
        try:
            return ErrorResponse.from_dict(response_data)
        except Exception as e:
            logger.error(f"Failed to parse error response: {e}")
            # Return generic error response on parsing failure
            return ErrorResponse(
                success=False,
                message="Unknown error occurred",
                error_details={"raw_response": response_data, "parse_error": str(e)}
            )

    def _validate_required_params(
        self,
        params: Dict[str, Any],
        required: List[str]
    ) -> None:
        """
        Validate that required parameters are present.

        Args:
            params: Parameters dictionary
            required: List of required parameter names

        Raises:
            TadReamkAPIError: If required parameters are missing
        """
        missing = []
        for param in required:
            if param not in params or params[param] is None:
                missing.append(param)

        if missing:
            raise TadReamkAPIError(
                f"Missing required parameters: {', '.join(missing)}"
            )

    def _clean_params(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Clean parameters by removing None values and empty strings.

        Args:
            params: Parameters dictionary

        Returns:
            Cleaned parameters dictionary
        """
        cleaned = {}
        for key, value in params.items():
            if value is not None and value != "":
                cleaned[key] = value
        return cleaned

    def _paginate(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        page_size: int = 50,
        max_pages: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Handle paginated requests and return all results.

        Args:
            endpoint: API endpoint
            params: Base parameters
            page_size: Number of items per page
            max_pages: Maximum number of pages to fetch (None for all)

        Returns:
            List of all items from all pages
        """
        all_items = []
        page = 1
        params = params or {}

        while True:
            # Add pagination parameters
            page_params = params.copy()
            page_params.update({
                'page': page,
                'page_size': page_size
            })

            response = self._get(endpoint, params=page_params)

            # Extract items (adjust field name based on actual API response)
            items = response.get('items', response.get('data', []))
            if not items:
                break

            all_items.extend(items)

            # Check if there are more pages
            has_next = response.get('has_next', False)
            if not has_next:
                break

            # Check max pages limit
            if max_pages and page >= max_pages:
                break

            page += 1

        logger.debug(f"Fetched {len(all_items)} items across {page} pages")
        return all_items

    def close(self) -> None:
        """
        Close service and clean up resources.

        This method can be overridden by subclasses to clean up
        service-specific resources.
        """
