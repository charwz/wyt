"""
Employee schemas.
"""
from datetime import date
from typing import Optional
from pydantic import Field, field_validator
from app.schemas.base import BaseSchema, BaseModelSchema, PaginationParams, FilterParams


class EmployeeBase(BaseSchema):
    """Base employee schema with common fields."""

    name: str = Field(..., min_length=1, max_length=50, description="Employee name")
    id_card: Optional[str] = Field(None, max_length=18, description="ID card number")
    contact: Optional[str] = Field(None, max_length=20, description="Contact phone")
    dept: Optional[str] = Field(None, max_length=50, description="Department")
    company: Optional[str] = Field(None, max_length=50, description="Company")
    position: Optional[str] = Field(None, max_length=50, description="Position")
    base_salary: float = Field(default=0.0, ge=0, description="Base salary")
    allowances: float = Field(default=0.0, ge=0, description="Allowances")
    total_salary: float = Field(default=0.0, ge=0, description="Total salary")
    entry_date: Optional[date] = Field(None, description="Entry date")
    leave_date: Optional[date] = Field(None, description="Leave date")
    status: str = Field(default="active", description="Employee status")

    @field_validator("id_card")
    def validate_id_card(cls, v: Optional[str]) -> Optional[str]:
        """Validate Chinese ID card format."""
        if v is None:
            return v
        # Basic validation - 15 or 18 digits
        v = v.strip()
        if len(v) not in (15, 18):
            raise ValueError("ID card must be 15 or 18 characters")
        return v


class EmployeeCreate(EmployeeBase):
    """Schema for creating an employee."""
    pass


class EmployeeUpdate(BaseSchema):
    """Schema for updating an employee."""

    name: Optional[str] = Field(None, min_length=1, max_length=50)
    id_card: Optional[str] = Field(None, max_length=18)
    contact: Optional[str] = Field(None, max_length=20)
    dept: Optional[str] = Field(None, max_length=50)
    company: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = Field(None, max_length=50)
    base_salary: Optional[float] = Field(None, ge=0)
    allowances: Optional[float] = Field(None, ge=0)
    total_salary: Optional[float] = Field(None, ge=0)
    entry_date: Optional[date] = None
    leave_date: Optional[date] = None
    status: Optional[str] = None


class EmployeeResponse(EmployeeBase, BaseModelSchema):
    """Schema for employee response."""
    pass


class EmployeeFilter(FilterParams, PaginationParams):
    """Schema for filtering employees."""

    dept: Optional[str] = None
    company: Optional[str] = None
    position: Optional[str] = None
    status: Optional[str] = None
    min_salary: Optional[float] = Field(None, ge=0)
    max_salary: Optional[float] = Field(None, ge=0)
