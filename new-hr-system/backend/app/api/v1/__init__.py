"""
API v1 router aggregation.
"""
from fastapi import APIRouter

from app.api.v1 import auth, users, employees, salaries, attendance, social, housing, dashboard

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(employees.router, prefix="/employees", tags=["Employees"])
api_router.include_router(salaries.router, prefix="/salaries", tags=["Salaries"])
api_router.include_router(attendance.router, prefix="/attendance", tags=["Attendance"])
api_router.include_router(social.router, prefix="/social-insurances", tags=["Social Insurance"])
api_router.include_router(housing.router, prefix="/housing-funds", tags=["Housing Fund"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
