"""
Attendance model for tracking employee attendance.
"""
from datetime import date, time
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text, Time, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.employee import Employee


class Attendance(Base):
    """Attendance record model for monthly attendance tracking."""

    __tablename__ = "attendances"

    # Relationships
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    employee: Mapped["Employee"] = relationship("Employee", back_populates="attendances")

    # Time period
    year_month: Mapped[str] = mapped_column(
        String(7),  # Format: YYYY-MM
        nullable=False,
        index=True
    )
    record_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Work schedule
    required_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("21.75"),
        nullable=False
    )  # Standard working days per month
    actual_work_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Late and early leave
    late_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    late_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    early_leave_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    early_leave_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Absence and leave
    absent_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    personal_leave_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    sick_leave_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    annual_leave_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    other_leave_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Overtime
    overtime_hours: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    overtime_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Business trip
    business_trip_days: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Clock records
    clock_in_time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    clock_out_time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)

    # Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",  # pending, confirmed, processed
        nullable=False
    )

    # Remarks
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Table configuration
    __table_args__ = (
        Index('ix_attendances_employee_year_month', 'employee_id', 'year_month'),
        Index('ix_attendances_status', 'status'),
    )

    def __repr__(self) -> str:
        return f"Attendance(id={self.id}, employee_id={self.employee_id}, year_month={self.year_month})"

    def calculate_attendance_rate(self) -> Decimal:
        """Calculate attendance rate as percentage."""
        if self.required_days <= 0:
            return Decimal("0.00")
        rate = (self.actual_work_days / self.required_days) * 100
        return rate.quantize(Decimal("0.01"))

    def to_dict(self) -> dict:
        """Convert attendance record to dictionary."""
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "year_month": self.year_month,
            "record_date": self.record_date.isoformat() if self.record_date else None,
            "required_days": float(self.required_days),
            "actual_work_days": float(self.actual_work_days),
            "attendance_rate": float(self.calculate_attendance_rate()),
            "late_count": self.late_count,
            "late_minutes": self.late_minutes,
            "early_leave_count": self.early_leave_count,
            "early_leave_minutes": self.early_leave_minutes,
            "absent_days": float(self.absent_days),
            "personal_leave_days": float(self.personal_leave_days),
            "sick_leave_days": float(self.sick_leave_days),
            "annual_leave_days": float(self.annual_leave_days),
            "other_leave_days": float(self.other_leave_days),
            "overtime_hours": float(self.overtime_hours),
            "overtime_days": float(self.overtime_days),
            "business_trip_days": float(self.business_trip_days),
            "clock_in_time": self.clock_in_time.isoformat() if self.clock_in_time else None,
            "clock_out_time": self.clock_out_time.isoformat() if self.clock_out_time else None,
            "status": self.status,
            "remarks": self.remarks,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
