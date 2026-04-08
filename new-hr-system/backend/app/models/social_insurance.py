"""
Social insurance model for tracking social security contributions.
"""
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, ForeignKey, Numeric, String, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.employee import Employee


class SocialInsurance(Base):
    """Social insurance record model for monthly contributions."""

    __tablename__ = "social_insurances"

    # Relationships
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    employee: Mapped["Employee"] = relationship("Employee")

    # Time period
    year_month: Mapped[str] = mapped_column(
        String(7),  # Format: YYYY-MM
        nullable=False,
        index=True
    )

    # Base amount for calculation
    base_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Pension insurance (养老保险)
    pension_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.1600"),  # 16%
        nullable=False
    )
    pension_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    pension_personal_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0800"),  # 8%
        nullable=False
    )
    pension_personal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Medical insurance (医疗保险)
    medical_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0850"),  # 8.5%
        nullable=False
    )
    medical_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    medical_personal_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0200"),  # 2%
        nullable=False
    )
    medical_personal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Unemployment insurance (失业保险)
    unemployment_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0050"),  # 0.5%
        nullable=False
    )
    unemployment_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    unemployment_personal_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0050"),  # 0.5%
        nullable=False
    )
    unemployment_personal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Work injury insurance (工伤保险) - Company only
    work_injury_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0020"),  # 0.2%
        nullable=False
    )
    work_injury_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Maternity insurance (生育保险) - Company only
    maternity_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0100"),  # 1%
        nullable=False
    )
    maternity_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Supplementary medical (补充医疗保险) - Company only
    supplementary_medical_company_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        default=Decimal("0.0000"),
        nullable=False
    )
    supplementary_medical_company_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Totals
    company_total: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    personal_total: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )
    grand_total: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Status and remarks
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",  # draft, calculated, confirmed
        nullable=False
    )
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Calculation info
    calculated_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )
    calculated_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Table configuration
    __table_args__ = (
        Index('ix_social_insurances_employee_year_month', 'employee_id', 'year_month'),
        Index('ix_social_insurances_status', 'status'),
    )

    def __repr__(self) -> str:
        return f"SocialInsurance(id={self.id}, employee_id={self.employee_id}, year_month={self.year_month})"

    def calculate_amounts(self) -> None:
        """Calculate all insurance amounts based on base amount and rates."""
        # Pension
        self.pension_company_amount = (self.base_amount * self.pension_company_rate).quantize(Decimal("0.01"))
        self.pension_personal_amount = (self.base_amount * self.pension_personal_rate).quantize(Decimal("0.01"))

        # Medical
        self.medical_company_amount = (self.base_amount * self.medical_company_rate).quantize(Decimal("0.01"))
        self.medical_personal_amount = (self.base_amount * self.medical_personal_rate).quantize(Decimal("0.01"))

        # Unemployment
        self.unemployment_company_amount = (self.base_amount * self.unemployment_company_rate).quantize(Decimal("0.01"))
        self.unemployment_personal_amount = (self.base_amount * self.unemployment_personal_rate).quantize(Decimal("0.01"))

        # Work injury
        self.work_injury_company_amount = (self.base_amount * self.work_injury_company_rate).quantize(Decimal("0.01"))

        # Maternity
        self.maternity_company_amount = (self.base_amount * self.maternity_company_rate).quantize(Decimal("0.01"))

        # Supplementary medical
        self.supplementary_medical_company_amount = (self.base_amount * self.supplementary_medical_company_rate).quantize(Decimal("0.01"))

        # Calculate totals
        self.company_total = (
            self.pension_company_amount +
            self.medical_company_amount +
            self.unemployment_company_amount +
            self.work_injury_company_amount +
            self.maternity_company_amount +
            self.supplementary_medical_company_amount
        )

        self.personal_total = (
            self.pension_personal_amount +
            self.medical_personal_amount +
            self.unemployment_personal_amount
        )

        self.grand_total = self.company_total + self.personal_total

    def to_dict(self) -> dict:
        """Convert social insurance record to dictionary."""
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "year_month": self.year_month,
            "base_amount": float(self.base_amount),
            "pension": {
                "company_rate": float(self.pension_company_rate),
                "company_amount": float(self.pension_company_amount),
                "personal_rate": float(self.pension_personal_rate),
                "personal_amount": float(self.pension_personal_amount),
            },
            "medical": {
                "company_rate": float(self.medical_company_rate),
                "company_amount": float(self.medical_company_amount),
                "personal_rate": float(self.medical_personal_rate),
                "personal_amount": float(self.medical_personal_amount),
            },
            "unemployment": {
                "company_rate": float(self.unemployment_company_rate),
                "company_amount": float(self.unemployment_company_amount),
                "personal_rate": float(self.unemployment_personal_rate),
                "personal_amount": float(self.unemployment_personal_amount),
            },
            "work_injury": {
                "company_rate": float(self.work_injury_company_rate),
                "company_amount": float(self.work_injury_company_amount),
            },
            "maternity": {
                "company_rate": float(self.maternity_company_rate),
                "company_amount": float(self.maternity_company_amount),
            },
            "supplementary_medical": {
                "company_rate": float(self.supplementary_medical_company_rate),
                "company_amount": float(self.supplementary_medical_company_amount),
            },
            "totals": {
                "company_total": float(self.company_total),
                "personal_total": float(self.personal_total),
                "grand_total": float(self.grand_total),
            },
            "status": self.status,
            "remarks": self.remarks,
            "calculated_by": self.calculated_by,
            "calculated_at": self.calculated_at.isoformat() if self.calculated_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
