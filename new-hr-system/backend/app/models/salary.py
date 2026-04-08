"""
Salary model for payroll management.
"""
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.employee import Employee


class Salary(Base):
    """Salary record model for monthly payroll."""

    __tablename__ = "salaries"

    # Relationships
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    employee: Mapped["Employee"] = relationship("Employee", back_populates="salaries")

    # Time period
    year_month: Mapped[str] = mapped_column(
        String(7),  # Format: YYYY-MM
        nullable=False,
        index=True
    )
    pay_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Income components
    base_salary: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    post_salary: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    performance: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    commission: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    full_attendance_bonus: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    allowance: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    other_income: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Deductions
    absence_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    absence_deduction: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    leave_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    leave_deduction: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    late_minutes: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    late_deduction: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    early_leave_minutes: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    early_leave_deduction: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Social insurance and housing fund
    social_insurance: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    housing_fund: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Tax
    taxable_income: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    tax: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Totals
    gross_salary: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    total_deduction: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    net_salary: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Additional info
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",  # draft, calculated, confirmed, paid
        nullable=False
    )

    # Audit fields
    calculated_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )
    calculated_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    confirmed_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )
    confirmed_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Table configuration
    __table_args__ = (
        Index('ix_salaries_employee_year_month', 'employee_id', 'year_month'),
        Index('ix_salaries_status', 'status'),
    )

    def __repr__(self) -> str:
        return f"Salary(id={self.id}, employee_id={self.employee_id}, year_month={self.year_month}, net={self.net_salary})"

    def calculate_gross(self) -> Decimal:
        """Calculate gross salary from income components."""
        return (
            self.base_salary +
            self.post_salary +
            self.performance +
            self.commission +
            self.full_attendance_bonus +
            self.allowance +
            self.other_income
        )

    def calculate_deductions(self) -> Decimal:
        """Calculate total deductions."""
        return (
            self.absence_deduction +
            self.leave_deduction +
            self.late_deduction +
            self.early_leave_deduction +
            self.social_insurance +
            self.housing_fund +
            self.tax
        )

    def to_dict(self) -> dict:
        """Convert salary record to dictionary."""
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "year_month": self.year_month,
            "pay_date": self.pay_date.isoformat() if self.pay_date else None,
            "base_salary": float(self.base_salary),
            "post_salary": float(self.post_salary),
            "performance": float(self.performance),
            "commission": float(self.commission),
            "full_attendance_bonus": float(self.full_attendance_bonus),
            "allowance": float(self.allowance),
            "other_income": float(self.other_income),
            "absence_days": float(self.absence_days),
            "absence_deduction": float(self.absence_deduction),
            "leave_days": float(self.leave_days),
            "leave_deduction": float(self.leave_deduction),
            "late_minutes": self.late_minutes,
            "late_deduction": float(self.late_deduction),
            "early_leave_minutes": self.early_leave_minutes,
            "early_leave_deduction": float(self.early_leave_deduction),
            "social_insurance": float(self.social_insurance),
            "housing_fund": float(self.housing_fund),
            "taxable_income": float(self.taxable_income),
            "tax": float(self.tax),
            "gross_salary": float(self.gross_salary),
            "total_deduction": float(self.total_deduction),
            "net_salary": float(self.net_salary),
            "remarks": self.remarks,
            "status": self.status,
            "calculated_by": self.calculated_by,
            "calculated_at": self.calculated_at.isoformat() if self.calculated_at else None,
            "confirmed_by": self.confirmed_by,
            "confirmed_at": self.confirmed_at.isoformat() if self.confirmed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
