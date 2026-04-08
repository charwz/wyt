"""
Base Pydantic schemas for the application.
"""
from datetime import datetime
from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel, ConfigDict, Field


# Base schemas

class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        str_strip_whitespace=True,
        validate_assignment=True,
    )


class TimestampSchema(BaseSchema):
    """Schema with timestamp fields."""

    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class IDSchema(BaseSchema):
    """Schema with ID field."""

    id: int = Field(..., description="Unique identifier", ge=1)


class BaseModelSchema(IDSchema, TimestampSchema):
    """Base schema for database models."""
    pass


# Pagination schemas

T = TypeVar("T")


class PaginationParams(BaseSchema):
    """Pagination parameters."""

    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")

    @property
    def offset(self) -> int:
        """Calculate offset for database query."""
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseSchema, Generic[T]):
    """Paginated response schema."""

    items: List[T] = Field(..., description="List of items")
    total: int = Field(..., ge=0, description="Total number of items")
    page: int = Field(..., ge=1, description="Current page")
    page_size: int = Field(..., ge=1, description="Items per page")
    pages: int = Field(..., ge=0, description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_prev: bool = Field(..., description="Whether there is a previous page")

    @classmethod
    def create(
        cls,
        items: List[T],
        total: int,
        page: int,
        page_size: int
    ) -> "PaginatedResponse[T]":
        """Create a paginated response."""
        pages = (total + page_size - 1) // page_size if total > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1
        )


# Common response schemas

class MessageResponse(BaseSchema):
    """Simple message response."""

    message: str = Field(..., description="Response message")


class ErrorResponse(BaseSchema):
    """Error response schema."""

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    code: str = Field(..., description="Error code")


class SuccessResponse(BaseSchema):
    """Success response with data."""

    success: bool = Field(default=True)
    message: str = Field(default="Operation successful")
    data: Optional[Any] = Field(None)


# Sorting schemas

class SortOrder:
    """Sort order constants."""

    ASC = "asc"
    DESC = "desc"


class SortParams(BaseSchema):
    """Sorting parameters."""

    sort_by: Optional[str] = Field(None, description="Field to sort by")
    sort_order: str = Field(default=SortOrder.ASC, description="Sort order (asc/desc)")

    @validator("sort_order")
    def validate_sort_order(cls, v: str) -> str:
        v = v.lower()
        if v not in (SortOrder.ASC, SortOrder.DESC):
            raise ValueError(f"sort_order must be '{SortOrder.ASC}' or '{SortOrder.DESC}'")
        return v


# Filtering schemas

class FilterParams(BaseSchema):
    """Base filter parameters."""

    search: Optional[str] = Field(None, description="Search query")

    class Config:
        extra = "allow"  # Allow additional filter fields


class DateRangeFilter(BaseSchema):
    """Date range filter."""

    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
