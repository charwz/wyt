"""
Employee API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_async_db_session
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,
    EmployeeFilter,
    PaginatedResponse
)
from app.services.employee_service import EmployeeService
from app.models.user import User

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[EmployeeResponse],
    summary="List employees",
    description="Get a paginated list of employees with optional filters."
)
async def list_employees(
    filters: EmployeeFilter = Depends(),
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """List employees with pagination and filters."""
    service = EmployeeService(db)
    return await service.get_employees(filters)


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create employee",
    description="Create a new employee record."
)
async def create_employee(
    employee: EmployeeCreate,
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """Create a new employee."""
    service = EmployeeService(db)
    return await service.create_employee(employee)


@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse,
    summary="Get employee",
    description="Get a specific employee by ID."
)
async def get_employee(
    employee_id: int,
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """Get employee by ID."""
    service = EmployeeService(db)
    return await service.get_employee(employee_id)


@router.put(
    "/{employee_id}",
    response_model=EmployeeResponse,
    summary="Update employee",
    description="Update an existing employee record."
)
async def update_employee(
    employee_id: int,
    employee: EmployeeUpdate,
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """Update an employee."""
    service = EmployeeService(db)
    return await service.update_employee(employee_id, employee)


@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete employee",
    description="Delete an employee record."
)
async def delete_employee(
    employee_id: int,
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """Delete an employee."""
    service = EmployeeService(db)
    await service.delete_employee(employee_id)
    return None


@router.post(
    "/import",
    summary="Import employees",
    description="Import employees from Excel file."
)
async def import_employees(
    # file: UploadFile = File(...),
    db: AsyncSession = Depends(get_async_db_session),
    current_user: User = Depends(get_current_active_user),
):
    """Import employees from Excel file."""
    # TODO: Implement Excel import
    pass
