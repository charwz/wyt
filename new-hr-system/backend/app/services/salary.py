"""
Salary service for payroll business logic.
"""
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BusinessException, DuplicateException, NotFoundException
from app.models.employee import Employee
from app.models.salary import Salary
from app.repositories.employee import employee_repository
from app.repositories.salary import salary_repository
from app.services.base import BaseService
from app.services.salary_calculation import salary_calculation_service


class SalaryService(BaseService[Salary]):
    """Service for salary business logic."""

    def __init__(self):
        super().__init__(salary_repository)
        self.repository = salary_repository

    async def create_salary(
        self,
        db: AsyncSession,
        *,
        obj_in: Dict[str, Any]
    ) -> Salary:
        """Create a new salary record with validation and calculation."""
        employee_id = obj_in.get("employee_id")
        year_month = obj_in.get("year_month")

        # Check employee exists
        employee = await employee_repository.get(db, employee_id)
        if not employee:
            raise NotFoundException(resource="Employee", identifier=str(employee_id))

        # Check for duplicate
        if await self.repository.exists_for_employee_month(
            db, employee_id=employee_id, year_month=year_month
        ):
            raise DuplicateException(
                resource="Salary",
                field=f"employee_id={employee_id}, year_month={year_month}"
            )

        # Perform salary calculation if not provided
        if not obj_in.get("calculated"):
            obj_in = await self._calculate_salary_fields(obj_in)

        # Create salary record
        return await self.create(db, obj_in=obj_in)

    async def update_salary(
        self,
        db: AsyncSession,
        *,
        id: int,
        obj_in: Dict[str, Any]
    ) -> Salary:
        """Update a salary record with recalculation."""
        salary = await self.get(db, id)

        # Check if salary is already paid
        if salary.status == "paid":
            raise BusinessException(
                message="Cannot modify a paid salary record",
                error_code="SALARY_PAID"
            )

        # Recalculate if income/deduction fields changed
        recalculate_fields = [
            "base_salary", "post_salary", "performance", "commission",
            "full_attendance_bonus", "allowance", "other_income",
            "absence_deduction", "leave_deduction", "late_deduction", "early_leave_deduction",
            "social_insurance", "housing_fund"
        ]

        needs_recalculation = any(field in obj_in for field in recalculate_fields)

        if needs_recalculation:
            # Merge existing data with updates
            current_data = {
                "base_salary": salary.base_salary,
                "post_salary": salary.post_salary,
                "performance": salary.performance,
                "commission": salary.commission,
                "full_attendance_bonus": salary.full_attendance_bonus,
                "allowance": salary.allowance,
                "other_income": salary.other_income,
                "absence_deduction": salary.absence_deduction,
                "leave_deduction": salary.leave_deduction,
                "late_deduction": salary.late_deduction,
                "early_leave_deduction": salary.early_leave_deduction,
                "social_insurance": salary.social_insurance,
                "housing_fund": salary.housing_fund,
            }
            current_data.update(obj_in)
            obj_in = await self._calculate_salary_fields(current_data)

        return await self.update(db, id=id, obj_in=obj_in)

    async def calculate_salary_preview(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        year_month: str,
        income_data: Dict[str, Decimal]
    ) -> Dict[str, Any]:
        """Calculate salary preview without saving."""
        # Get employee info for base salary if not provided
        if "base_salary" not in income_data:
            employee = await employee_repository.get(db, employee_id)
            if employee and employee.base_salary:
                income_data["base_salary"] = employee.base_salary
            else:
                income_data["base_salary"] = Decimal("0")

        # Add default values for missing fields
        defaults = {
            "post_salary": Decimal("0"),
            "performance": Decimal("0"),
            "commission": Decimal("0"),
            "full_attendance_bonus": Decimal("0"),
            "allowance": Decimal("0"),
            "other_income": Decimal("0"),
            "absence_deduction": Decimal("0"),
            "leave_deduction": Decimal("0"),
            "late_deduction": Decimal("0"),
            "early_leave_deduction": Decimal("0"),
            "social_insurance": Decimal("0"),
            "housing_fund": Decimal("0"),
        }
        defaults.update(income_data)

        # Calculate salary
        calculation = salary_calculation_service.calculate_salary(**defaults)

        return {
            "employee_id": employee_id,
            "year_month": year_month,
            **calculation
        }

    async def confirm_salary(
        self,
        db: AsyncSession,
        *,
        salary_id: int,
        confirmed_by: int
    ) -> Salary:
        """Confirm a calculated salary record."""
        salary = await self.get(db, salary_id)

        if salary.status != "calculated":
            raise BusinessException(
                message=f"Cannot confirm salary with status: {salary.status}",
                error_code="INVALID_STATUS"
            )

        from datetime import date

        update_data = {
            "status": "confirmed",
            "confirmed_by": confirmed_by,
            "confirmed_at": date.today()
        }

        return await self.update(db, id=salary_id, obj_in=update_data)

    async def get_monthly_summary(
        self,
        db: AsyncSession,
        *,
        year_month: str
    ) -> dict:
        """Get summary statistics for a month."""
        return await self.repository.get_monthly_summary(db, year_month=year_month)

    async def get_annual_summary(
        self,
        db: AsyncSession,
        *,
        year: str
    ) -> dict:
        """Get annual summary statistics."""
        return await self.repository.get_annual_summary(db, year=year)

    async def _calculate_salary_fields(self, obj_in: dict) -> dict:
        """Calculate derived salary fields using the calculation service."""
        # Extract calculation parameters
        params = {
            "base_salary": obj_in.get("base_salary", Decimal("0")),
            "post_salary": obj_in.get("post_salary", Decimal("0")),
            "performance": obj_in.get("performance", Decimal("0")),
            "commission": obj_in.get("commission", Decimal("0")),
            "full_attendance_bonus": obj_in.get("full_attendance_bonus", Decimal("0")),
            "allowance": obj_in.get("allowance", Decimal("0")),
            "other_income": obj_in.get("other_income", Decimal("0")),
            "absence_deduction": obj_in.get("absence_deduction", Decimal("0")),
            "leave_deduction": obj_in.get("leave_deduction", Decimal("0")),
            "late_deduction": obj_in.get("late_deduction", Decimal("0")),
            "early_leave_deduction": obj_in.get("early_leave_deduction", Decimal("0")),
            "social_insurance": obj_in.get("social_insurance", Decimal("0")),
            "housing_fund": obj_in.get("housing_fund", Decimal("0")),
        }

        # Calculate using service
        calculation = salary_calculation_service.calculate_salary(**params)

        # Update obj_in with calculated values
        obj_in["gross_salary"] = calculation["gross_salary"]
        obj_in["taxable_income"] = calculation["taxable_income"]
        obj_in["tax"] = calculation["tax"]
        obj_in["total_deduction"] = calculation["total_deduction"]
        obj_in["net_salary"] = calculation["net_salary"]
        obj_in["calculated"] = True

        return obj_in


# Service instance
salary_service = SalaryService()
