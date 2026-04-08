"""
Salary calculation service with tax computation.
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple

# Tax threshold and brackets (2024 China Individual Income Tax)
TAX_THRESHOLD = Decimal("5000")  # Monthly threshold

# Tax brackets: (upper_limit, rate, quick_deduction)
TAX_BRACKETS = [
    (Decimal("3000"), Decimal("0.03"), Decimal("0")),
    (Decimal("12000"), Decimal("0.10"), Decimal("210")),
    (Decimal("25000"), Decimal("0.20"), Decimal("1410")),
    (Decimal("35000"), Decimal("0.25"), Decimal("2660")),
    (Decimal("55000"), Decimal("0.30"), Decimal("4410")),
    (Decimal("80000"), Decimal("0.35"), Decimal("7160")),
    (None, Decimal("0.45"), Decimal("15160")),  # Above 80000
]


class SalaryCalculationService:
    """Service for calculating salary components and taxes."""

    @staticmethod
    def calculate_tax(taxable_income: Decimal) -> Decimal:
        """
        Calculate individual income tax based on taxable income.

        Args:
            taxable_income: Taxable income after deductions

        Returns:
            Calculated tax amount
        """
        if taxable_income <= 0:
            return Decimal("0.00")

        # Find applicable tax bracket
        remaining = taxable_income
        total_tax = Decimal("0")

        for i, (limit, rate, deduction) in enumerate(TAX_BRACKETS):
            if limit is None or remaining <= limit:
                # Apply quick calculation method for this bracket
                tax = remaining * rate - deduction
                total_tax += tax
                break
            else:
                # Calculate tax for full bracket
                if i == 0:
                    bracket_tax = limit * rate
                else:
                    prev_limit = TAX_BRACKETS[i - 1][0]
                    bracket_tax = (limit - prev_limit) * rate

                total_tax += bracket_tax
                remaining -= (limit - (TAX_BRACKETS[i - 1][0] if i > 0 else Decimal("0")))

        return total_tax.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @classmethod
    def calculate_salary(
        cls,
        *,
        base_salary: Decimal,
        post_salary: Decimal = Decimal("0"),
        performance: Decimal = Decimal("0"),
        commission: Decimal = Decimal("0"),
        full_attendance_bonus: Decimal = Decimal("0"),
        allowance: Decimal = Decimal("0"),
        other_income: Decimal = Decimal("0"),
        absence_deduction: Decimal = Decimal("0"),
        leave_deduction: Decimal = Decimal("0"),
        late_deduction: Decimal = Decimal("0"),
        early_leave_deduction: Decimal = Decimal("0"),
        social_insurance: Decimal = Decimal("0"),
        housing_fund: Decimal = Decimal("0"),
        tax_threshold: Decimal = TAX_THRESHOLD,
    ) -> dict:
        """
        Calculate complete salary breakdown.

        Args:
            Various salary components and deductions

        Returns:
            Dictionary with complete salary calculation
        """
        # Calculate gross salary
        gross_salary = (
            base_salary +
            post_salary +
            performance +
            commission +
            full_attendance_bonus +
            allowance +
            other_income
        )

        # Calculate total deductions (before tax)
        attendance_deductions = (
            absence_deduction +
            leave_deduction +
            late_deduction +
            early_leave_deduction
        )

        # Calculate taxable income
        taxable_income = (
            gross_salary -
            attendance_deductions -
            social_insurance -
            housing_fund -
            tax_threshold
        )

        # Calculate tax
        tax = cls.calculate_tax(taxable_income)

        # Calculate total deduction
        total_deduction = (
            attendance_deductions +
            social_insurance +
            housing_fund +
            tax
        )

        # Calculate net salary
        net_salary = gross_salary - total_deduction

        return {
            "gross_salary": gross_salary.quantize(Decimal("0.01")),
            "taxable_income": taxable_income.quantize(Decimal("0.01")),
            "tax": tax,
            "total_deduction": total_deduction.quantize(Decimal("0.01")),
            "net_salary": net_salary.quantize(Decimal("0.01")),
            "breakdown": {
                "income": {
                    "base_salary": base_salary,
                    "post_salary": post_salary,
                    "performance": performance,
                    "commission": commission,
                    "full_attendance_bonus": full_attendance_bonus,
                    "allowance": allowance,
                    "other_income": other_income,
                },
                "deductions": {
                    "attendance": {
                        "absence": absence_deduction,
                        "leave": leave_deduction,
                        "late": late_deduction,
                        "early_leave": early_leave_deduction,
                    },
                    "insurance": {
                        "social": social_insurance,
                        "housing": housing_fund,
                    },
                    "tax": tax,
                }
            }
        }


# Service instance
salary_calculation_service = SalaryCalculationService()
