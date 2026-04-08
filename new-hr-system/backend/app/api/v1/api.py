"""
API router aggregation for v1 endpoints.
"""
from fastapi import APIRouter

from app.api.v1 import auth, dashboard, employees, salaries, users

# Create main API router
api_router = APIRouter()

# Include all module routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
    responses={401: {"description": "Unauthorized"}}
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
    responses={401: {"description": "Unauthorized"}, 403: {"description": "Forbidden"}}
)

api_router.include_router(
    employees.router,
    prefix="/employees",
    tags=["Employees"],
    responses={401: {"description": "Unauthorized"}, 403: {"description": "Forbidden"}}
)

api_router.include_router(
    salaries.router,
    prefix="/salaries",
    tags=["Salaries"],
    responses={401: {"description": "Unauthorized"}, 403: {"description": "Forbidden"}}
)

api_router.include_router(
    dashboard.router,
    prefix="/dashboard",
    tags=["Dashboard"],
    responses={401: {"description": "Unauthorized"}}
)
