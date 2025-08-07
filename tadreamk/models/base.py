"""
Base model classes for TadReamk SDK.

This module provides base classes for all data models and response objects,
offering common functionality for serialization, validation, and type safety.
"""

from typing import Dict, Any, Optional, Type, TypeVar
from datetime import datetime, timedelta

from pydantic import BaseModel as PydanticBaseModel, Field, ConfigDict


T = TypeVar('T', bound='BaseModel')


class BaseModel(PydanticBaseModel):
    """
    Base model class for all TadReamk data models.

    This class provides common functionality for data validation,
    serialization, and type safety using Pydantic.
    """

    model_config = ConfigDict(
        # Allow extra fields for forward compatibility
        extra='allow',
        # Use enum values instead of enum objects in serialization
        use_enum_values=True,
        # Validate assignments after model creation
        validate_assignment=True,
        # Allow population by field name or alias
        populate_by_name=True,
        # Serialize datetime objects as ISO strings
        json_encoders={
            datetime: lambda v: v.isoformat() if v else None
        }
    )

    def to_dict(self, exclude_none: bool = True) -> Dict[str, Any]:
        """
        Convert model to dictionary.

        Args:
            exclude_none: Whether to exclude None values

        Returns:
            Dictionary representation of the model
        """
        return self.model_dump(exclude_none=exclude_none)

    def to_json(self, exclude_none: bool = True) -> str:
        """
        Convert model to JSON string.

        Args:
            exclude_none: Whether to exclude None values

        Returns:
            JSON string representation of the model
        """
        return self.model_dump_json(exclude_none=exclude_none)

    @classmethod
    def from_dict(cls: Type[T], data: Dict[str, Any]) -> T:
        """
        Create model instance from dictionary.

        Args:
            data: Dictionary containing model data

        Returns:
            Model instance
        """
        return cls.model_validate(data)

    @classmethod
    def from_json(cls: Type[T], json_str: str) -> T:
        """
        Create model instance from JSON string.

        Args:
            json_str: JSON string containing model data

        Returns:
            Model instance
        """
        return cls.model_validate_json(json_str)


class BaseResponse(BaseModel):
    """
    Base response model for all API responses.

    This class provides common fields and functionality that are present
    in all TadReamk API responses.
    """

    # Response metadata
    success: bool = Field(
        description="Whether the request was successful"
    )

    message: Optional[str] = Field(
        default=None,
        description="Human-readable message about the response"
    )

    # Request tracking
    request_id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the request"
    )

    # Timing information
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Timestamp when the response was generated"
    )

    processing_time_ms: Optional[int] = Field(
        default=None,
        description="Processing time in milliseconds"
    )

    # API version info
    api_version: Optional[str] = Field(
        default=None,
        description="API version that processed the request"
    )

    def is_successful(self) -> bool:
        """
        Check if the response indicates success.

        Returns:
            True if response is successful, False otherwise
        """
        return self.success

    def get_error_message(self) -> Optional[str]:
        """
        Get error message if response failed.

        Returns:
            Error message or None if successful
        """
        if self.success:
            return None
        return self.message or "Unknown error occurred"


class PaginatedResponse(BaseResponse):
    """
    Base class for paginated API responses.

    This class provides common pagination fields for responses that
    return multiple items across multiple pages.
    """

    # Pagination metadata
    total_count: Optional[int] = Field(
        default=None,
        description="Total number of items across all pages"
    )

    page: Optional[int] = Field(
        default=None,
        description="Current page number (1-based)"
    )

    page_size: Optional[int] = Field(
        default=None,
        description="Number of items per page"
    )

    total_pages: Optional[int] = Field(
        default=None,
        description="Total number of pages"
    )

    has_next: Optional[bool] = Field(
        default=None,
        description="Whether there are more pages available"
    )

    has_previous: Optional[bool] = Field(
        default=None,
        description="Whether there are previous pages available"
    )

    next_page: Optional[int] = Field(
        default=None,
        description="Next page number, if available"
    )

    previous_page: Optional[int] = Field(
        default=None,
        description="Previous page number, if available"
    )

    def get_pagination_info(self) -> Dict[str, Any]:
        """
        Get pagination information as a dictionary.

        Returns:
            Dictionary containing pagination details
        """
        return {
            "total_count": self.total_count,
            "page": self.page,
            "page_size": self.page_size,
            "total_pages": self.total_pages,
            "has_next": self.has_next,
            "has_previous": self.has_previous,
            "next_page": self.next_page,
            "previous_page": self.previous_page,
        }


class TimestampedModel(BaseModel):
    """
    Base model for objects with timestamp fields.

    This class provides common timestamp fields for models that track
    creation and modification times.
    """

    created_at: Optional[datetime] = Field(
        default=None,
        description="Timestamp when the object was created"
    )

    updated_at: Optional[datetime] = Field(
        default=None,
        description="Timestamp when the object was last updated"
    )

    def is_recently_created(self, hours: int = 24) -> bool:
        """
        Check if object was created recently.

        Args:
            hours: Number of hours to consider as "recent"

        Returns:
            True if created within the specified hours, False otherwise
        """
        if not self.created_at:
            return False

        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.created_at > cutoff

    def is_recently_updated(self, hours: int = 24) -> bool:
        """
        Check if object was updated recently.

        Args:
            hours: Number of hours to consider as "recent"

        Returns:
            True if updated within the specified hours, False otherwise
        """
        if not self.updated_at:
            return False

        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.updated_at > cutoff
