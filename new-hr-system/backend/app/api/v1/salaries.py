"""
Salary API endpoints for payroll management.
"""
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.exceptions import DuplicateException, NotFoundException
from app.models.user import User
from app.schemas.salary import (
    SalaryCalculateRequest,
    SalaryCalculateResponse,
    SalaryCreate,
    SalaryFilterParams,
    SalaryListResponse,
    SalaryResponse,
    SalarySummaryResponse,
    SalaryUpdate,
)
from app.services.salary import salary_service

router = APIRouter()


@router.get(
    "/",
    response_model=SalaryListResponse,
    summary="获取薪资列表",
    description="获取分页的薪资记录列表，支持筛选",
)
async def list_salaries(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页记录数"),
    year_month: str = Query(None, description="年月 (YYYY-MM)"),
    employee_id: int = Query(None, description="员工ID"),
    status: str = Query(None, description="状态"),
) -> Any:
    """Get paginated list of salary records."""
    # Build filter
    if year_month or employee_id or status:
        # Use filtered query
        if employee_id:
            items = await salary_service.get_by_employee(
                db, employee_id=employee_id, skip=skip, limit=limit
            )
        elif year_month:
            items = await salary_service.get_by_month(
                db, year_month=year_month, skip=skip, limit=limit
            )
        elif status:
            items = await salary_service.get_by_status(
                db, status=status, skip=skip, limit=limit
            )
        total = len(items)  # Simplified, should use count query
    else:
        # Get all
        items = await salary_service.get_multi(db, skip=skip, limit=limit)
        total = await salary_service.count(db)

    return SalaryListResponse(
        items=[SalaryResponse.model_validate(item) for item in items],
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        pages=(total + limit - 1) // limit if total > 0 else 1
    )


@router.post(
    "/",
    response_model=SalaryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建薪资记录",
    description="创建新的薪资记录，自动计算薪资和个税",
)
async def create_salary(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    salary_in: SalaryCreate
) -> Any:
    """Create a new salary record."""
    try:
        salary = await salary_service.create_salary(
            db, obj_in=salary_in.model_dump(exclude_unset=True)
        )
        return salary
    except DuplicateException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.get(
    "/{salary_id}",
    response_model=SalaryResponse,
    summary="获取薪资详情",
    description="根据ID获取薪资记录详情",
)
async def get_salary(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    salary_id: int
) -> Any:
    """Get salary record by ID."""
    try:
        salary = await salary_service.get(db, id=salary_id)
        return salary
    except NotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"薪资记录不存在: {salary_id}"
        )


@router.put(
    "/{salary_id}",
    response_model=SalaryResponse,
    summary="更新薪资记录",
    description="更新薪资记录，自动重新计算",
)
async def update_salary(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    salary_id: int,
    salary_in: SalaryUpdate
) -> Any:
    """Update a salary record."""
    try:
        salary = await salary_service.update_salary(
            db,
            id=salary_id,
            obj_in=salary_in.model_dump(exclude_unset=True)
        )
        return salary
    except NotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"薪资记录不存在: {salary_id}"
        )


@router.delete(
    "/{salary_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除薪资记录",
    description="删除薪资记录",
)
async def delete_salary(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    salary_id: int
) -> None:
    """Delete a salary record."""
    try:
        salary = await salary_service.get(db, id=salary_id)

        # Check if salary is already paid
        if salary.status == "paid":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="已发放的薪资记录不能删除"
            )

        await salary_service.delete(db, id=salary_id)
    except NotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"薪资记录不存在: {salary_id}"
        )


@router.post(
    "/calculate-preview",
    response_model=SalaryCalculateResponse,
    summary="薪资计算预览",
    description="计算薪资预览，不保存记录",
)
async def calculate_salary_preview(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    calculation_in: SalaryCalculateRequest
) -> Any:
    """Calculate salary preview without saving."""
    result = await salary_service.calculate_salary_preview(
        db,
        employee_id=calculation_in.employee_id,
        year_month=calculation_in.year_month,
        income_data=calculation_in.model_dump(exclude={"employee_id", "year_month"}, exclude_none=True)
    )
    return result


@router.get(
    "/statistics/summary",
    response_model=SalarySummaryResponse,
    summary="获取薪资统计",
    description="获取指定月份的薪资统计数据",
)
async def get_salary_statistics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    year_month: str = Query(..., description="年月 (YYYY-MM)"),
) -> Any:
    """Get salary statistics for a month."""
    summary = await salary_service.get_monthly_summary(db, year_month=year_month)
    return SalarySummaryResponse(year_month=year_month, **summary)


@router.post(
    "/{salary_id}/confirm",
    response_model=SalaryResponse,
    summary="确认薪资",
    description="确认已计算的薪资记录",
)
async def confirm_salary(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    salary_id: int,
) -> Any:
    """Confirm a calculated salary record."""
    try:
        salary = await salary_service.confirm_salary(
            db,
            salary_id=salary_id,
            confirmed_by=current_user.id
        )
        return salary
    except NotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"薪资记录不存在: {salary_id}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
