"""
Pytest fixtures and configuration.
"""
import asyncio
import os
from datetime import date
from decimal import Decimal
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.core.security import get_password_hash
from app.db.session import get_db
from app.main import app
from app.models.base import Base
from app.models.employee import Employee
from app.models.salary import Salary
from app.models.user import User

# Use test database
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/hr_system_test"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True,
)

# Create test session factory
TestingSessionLocal = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(scope="session")
async def db_engine():
    """Create test database engine and tables."""
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield test_engine

    # Cleanup
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a fresh database session for a test."""
    async with TestingSessionLocal() as session:
        yield session
        # Rollback after test
        await session.rollback()


@pytest.fixture
def override_get_db(db_session: AsyncSession):
    """Override the get_db dependency."""
    async def _get_db():
        yield db_session

    return _get_db


@pytest_asyncio.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async def _get_db():
        yield db_session

    # Override the dependency
    app.dependency_overrides[get_db] = _get_db

    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

    # Clear overrides after test
    app.dependency_overrides.clear()


# ============== Test Data Fixtures ==============

@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=get_password_hash("testpass123"),
        full_name="Test User",
        role="user",
        is_active=True
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_admin(db_session: AsyncSession) -> User:
    """Create a test admin user."""
    admin = User(
        username="admin",
        email="admin@example.com",
        hashed_password=get_password_hash("adminpass123"),
        full_name="Admin User",
        role="admin",
        is_active=True,
        is_superuser=True
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin


@pytest_asyncio.fixture
async def test_employee(db_session: AsyncSession) -> Employee:
    """Create a test employee."""
    employee = Employee(
        name="张三",
        id_card="110101199001011234",
        gender="male",
        contact="13800138000",
        email="zhangsan@example.com",
        company="科技有限公司",
        dept="技术部",
        position="高级工程师",
        job_title="后端开发",
        employee_number="EMP001",
        base_salary=Decimal("15000.00"),
        post_salary=Decimal("3000.00"),
        allowances=Decimal("2000.00"),
        total_salary=Decimal("20000.00"),
        entry_date=date(2020, 1, 15),
        status="active",
        employee_type="full_time"
    )
    db_session.add(employee)
    await db_session.commit()
    await db_session.refresh(employee)
    return employee


@pytest_asyncio.fixture
async def test_salary(db_session: AsyncSession, test_employee: Employee) -> Salary:
    """Create a test salary record."""
    salary = Salary(
        employee_id=test_employee.id,
        year_month="2024-01",
        base_salary=Decimal("15000.00"),
        post_salary=Decimal("3000.00"),
        performance=Decimal("2000.00"),
        full_attendance_bonus=Decimal("500.00"),
        gross_salary=Decimal("20500.00"),
        social_insurance=Decimal("2000.00"),
        housing_fund=Decimal("1500.00"),
        taxable_income=Decimal("12000.00"),
        tax=Decimal("490.00"),
        total_deduction=Decimal("3990.00"),
        net_salary=Decimal("16510.00"),
        status="confirmed"
    )
    db_session.add(salary)
    await db_session.commit()
    await db_session.refresh(salary)
    return salary


# ============== Pytest Configuration ==============

def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line("markers", "asyncio: mark test as async")
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "api: mark test as API test")


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
