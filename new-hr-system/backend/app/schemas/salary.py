"""
Salary Pydantic schemas for request/response validation.
"""
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.base import ResponseBase


# ============== Base Schemas ==============

class SalaryBase(BaseModel):
    """Base salary schema with common fields."""

    # Time period
    year_month: str = Field(..., pattern=r"^\d{4}-\d{2}$", description="年月 (YYYY-MM)")
    pay_date: Optional[date] = Field(None, description="发薪日期")

    # Income components
    base_salary: Decimal = Field(default=Decimal("0.00"), ge=0, description="基本工资")
    post_salary: Decimal = Field(default=Decimal("0.00"), ge=0, description="岗位工资")
    performance: Decimal = Field(default=Decimal("0.00"), ge=0, description="绩效工资")
    commission: Decimal = Field(default=Decimal("0.00"), ge=0, description="提成")
    full_attendance_bonus: Decimal = Field(default=Decimal("0.00"), ge=0, description="全勤奖")
    allowance: Decimal = Field(default=Decimal("0.00"), ge=0, description="津贴")
    other_income: Decimal = Field(default=Decimal("0.00"), ge=0, description="其他收入")

    # Attendance deductions
    absence_days: Decimal = Field(default=Decimal("0.00"), ge=0, description="旷工天数")
    absence_deduction: Decimal = Field(default=Decimal("0.00"), ge=0, description="旷工扣款")
    leave_days: Decimal = Field(default=Decimal("0.00"), ge=0, description="请假天数")
    leave_deduction: Decimal = Field(default=Decimal("0.00"), ge=0, description="请假扣款")
    late_minutes: int = Field(default=0, ge=0, description="迟到分钟数")
    late_deduction: Decimal = Field(default=Decimal("0.00"), ge=0, description="迟到扣款")
    early_leave_minutes: int = Field(default=0, ge=0, description="早退分钟数")
    early_leave_deduction: Decimal = Field(default=Decimal("0.00"), ge=0, description="早退扣款")

    # Insurance and fund
    social_insurance: Decimal = Field(default=Decimal("0.00"), ge=0, description="社保扣款")
    housing_fund: Decimal = Field(default=Decimal("0.00"), ge=0, description="公积金扣款")

    # Remarks
    remarks: Optional[str] = Field(None, max_length=1000, description="备注")


# ============== Request Schemas ==============

class SalaryCreate(SalaryBase):
    """Schema for creating a new salary record."""

    employee_id: int = Field(..., gt=0, description="员工ID")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "employee_id": 1,
                "year_month": "2024-01",
                "base_salary": "8000.00",
                "post_salary": "2000.00",
                "performance": "1500.00",
                "full_attendance_bonus": "200.00",
                "social_insurance": "1500.00",
                "housing_fund": "1000.00"
            }
        }
    )


class SalaryUpdate(BaseModel):
    """Schema for updating a salary record."""

    # All fields are optional for update
    year_month: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}$")
    pay_date: Optional[date] = None

    # Income components
    base_salary: Optional[Decimal] = Field(None, ge=0)
    post_salary: Optional[Decimal] = Field(None, ge=0)
    performance: Optional[Decimal] = Field(None, ge=0)
    commission: Optional[Decimal] = Field(None, ge=0)
    full_attendance_bonus: Optional[Decimal] = Field(None, ge=0)
    allowance: Optional[Decimal] = Field(None, ge=0)
    other_income: Optional[Decimal] = Field(None, ge=0)

    # Attendance deductions
    absence_days: Optional[Decimal] = Field(None, ge=0)
    absence_deduction: Optional[Decimal] = Field(None, ge=0)
    leave_days: Optional[Decimal] = Field(None, ge=0)
    leave_deduction: Optional[Decimal] = Field(None, ge=0)
    late_minutes: Optional[int] = Field(None, ge=0)
    late_deduction: Optional[Decimal] = Field(None, ge=0)
    early_leave_minutes: Optional[int] = Field(None, ge=0)
    early_leave_deduction: Optional[Decimal] = Field(None, ge=0)

    # Insurance and fund
    social_insurance: Optional[Decimal] = Field(None, ge=0)
    housing_fund: Optional[Decimal] = Field(None, ge=0)

    # Remarks
    remarks: Optional[str] = Field(None, max_length=1000)

    # Status
    status: Optional[str] = Field(None, pattern=r"^(draft|calculated|confirmed|paid)$")


class SalaryCalculateRequest(BaseModel):
    """Schema for salary calculation preview."""

    employee_id: int = Field(..., gt=0)
    year_month: str = Field(..., pattern=r"^\d{4}-\d{2}$")

    # Income components (optional, will use employee's base salary if not provided)
    base_salary: Optional[Decimal] = Field(None, ge=0)
    post_salary: Optional[Decimal] = Field(None, ge=0)
    performance: Optional[Decimal] = Field(None, ge=0)
    commission: Optional[Decimal] = Field(None, ge=0)
    full_attendance_bonus: Optional[Decimal] = Field(None, ge=0)
    allowance: Optional[Decimal] = Field(None, ge=0)
    other_income: Optional[Decimal] = Field(None, ge=0)

    # Deductions
    absence_deduction: Optional[Decimal] = Field(default=Decimal("0"), ge=0)
    leave_deduction: Optional[Decimal] = Field(default=Decimal("0"), ge=0)
    late_deduction: Optional[Decimal] = Field(default=Decimal("0"), ge=0)
    early_leave_deduction: Optional[Decimal] = Field(default=Decimal("0"), ge=0)
    social_insurance: Optional[Decimal] = Field(default=Decimal("0"), ge=0)
    housing_fund: Optional[Decimal] = Field(default=Decimal("0"), ge=0)


# ============== Response Schemas ==============

class SalaryResponse(ResponseBase, SalaryBase):
    """Schema for salary response."""

    id: int
    employee_id: int

    # Calculated fields
    taxable_income: Decimal
    tax: Decimal
    gross_salary: Decimal
    total_deduction: Decimal
    net_salary: Decimal

    # Status
    status: str

    # Audit
    calculated_by: Optional[int] = None
    calculated_at: Optional[date] = None
    confirmed_by: Optional[int] = None
    confirmed_at: Optional[date] = None

    # Metadata
    created_at: Optional[date] = None
    updated_at: Optional[date] = None


class SalaryListResponse(BaseModel):
    """Schema for salary list response."""

    items: List[SalaryResponse]
    total: int
    page: int
    page_size: int
    pages: int


class SalarySummaryResponse(BaseModel):
    """Schema for salary summary response."""

    year_month: str
    count: int
    total_gross: float
    total_net: float
    total_social: float
    total_housing: float
    total_tax: float
    avg_net: float


class SalaryBreakdownResponse(BaseModel):
    """Schema for detailed salary breakdown."""

    gross_salary: Decimal
    taxable_income: Decimal
    tax: Decimal
    total_deduction: Decimal
    net_salary: Decimal

    income: Dict[str, Decimal]
    deductions: Dict[str, Dict[str, Decimal]]


class SalaryCalculateResponse(BaseModel):
    """Schema for salary calculation preview response."""

    employee_id: int
    year_month: str
    gross_salary: Decimal
    taxable_income: Decimal
    tax: Decimal
    total_deduction: Decimal
    net_salary: Decimal
    breakdown: Dict[str, Any]


# ============== Filter/Search Schemas ==============

class SalaryFilterParams(BaseModel):
    """Schema for salary filter parameters."""

    year_month: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}$")
    status: Optional[str] = Field(None, pattern=r"^(draft|calculated|confirmed|paid)$")
    employee_id: Optional[int] = None

    # Pagination
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    # Sorting
    sort_by: Optional[str] = None
    sort_order: str = Field(default="desc", pattern=r"^(asc|desc)$")
