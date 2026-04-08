"""
Salary repository for payroll data access.
"""
from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.salary import Salary
from app.repositories.base import BaseRepository


class SalaryRepository(BaseRepository[Salary]):
    """Repository for Salary model."""

    def __init__(self):
        super().__init__(Salary)

    async def get_by_employee_and_month(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        year_month: str
    ) -> Optional[Salary]:
        """Get salary record by employee and month."""
        result = await db.execute(
            select(self.model).where(
                and_(
                    self.model.employee_id == employee_id,
                    self.model.year_month == year_month
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_by_employee(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Salary]:
        """Get all salary records for an employee."""
        result = await db.execute(
            select(self.model)
            .where(self.model.employee_id == employee_id)
            .order_by(self.model.year_month.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_month(
        self,
        db: AsyncSession,
        *,
        year_month: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Salary]:
        """Get all salary records for a specific month."""
        result = await db.execute(
            select(self.model)
            .where(self.model.year_month == year_month)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_status(
        self,
        db: AsyncSession,
        *,
        status: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Salary]:
        """Get salary records by status."""
        result = await db.execute(
            select(self.model)
            .where(self.model.status == status)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_monthly_summary(
        self,
        db: AsyncSession,
        *,
        year_month: str
    ) -> dict:
        """Get summary statistics for a month."""
        result = await db.execute(
            select(
                func.count(self.model.id).label("count"),
                func.sum(self.model.gross_salary).label("total_gross"),
                func.sum(self.model.net_salary).label("total_net"),
                func.sum(self.model.social_insurance).label("total_social"),
                func.sum(self.model.housing_fund).label("total_housing"),
                func.sum(self.model.tax).label("total_tax"),
                func.avg(self.model.net_salary).label("avg_net")
            ).where(self.model.year_month == year_month)
        )
        row = result.one()
        return {
            "count": row.count or 0,
            "total_gross": float(row.total_gross) if row.total_gross else 0.0,
            "total_net": float(row.total_net) if row.total_net else 0.0,
            "total_social": float(row.total_social) if row.total_social else 0.0,
            "total_housing": float(row.total_housing) if row.total_housing else 0.0,
            "total_tax": float(row.total_tax) if row.total_tax else 0.0,
            "avg_net": float(row.avg_net) if row.avg_net else 0.0,
        }

    async def get_annual_summary(
        self,
        db: AsyncSession,
        *,
        year: str
    ) -> dict:
        """Get annual summary statistics."""
        year_pattern = f"{year}-%"
        result = await db.execute(
            select(
                func.count(self.model.id).label("count"),
                func.sum(self.model.gross_salary).label("total_gross"),
                func.sum(self.model.net_salary).label("total_net"),
                func.sum(self.model.tax).label("total_tax")
            ).where(self.model.year_month.like(year_pattern))
        )
        row = result.one()
        return {
            "year": year,
            "count": row.count or 0,
            "total_gross": float(row.total_gross) if row.total_gross else 0.0,
            "total_net": float(row.total_net) if row.total_net else 0.0,
            "total_tax": float(row.total_tax) if row.total_tax else 0.0,
        }

    async def exists_for_employee_month(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        year_month: str,
        exclude_id: int = None
    ) -> bool:
        """Check if salary record exists for employee and month."""
        query = select(self.model.id).where(
            and_(
                self.model.employee_id == employee_id,
                self.model.year_month == year_month
            )
        )

        if exclude_id:
            query = query.where(self.model.id != exclude_id)

        result = await db.execute(query)
        return result.scalar_one_or_none() is not None


# Repository instance
salary_repository = SalaryRepository()
