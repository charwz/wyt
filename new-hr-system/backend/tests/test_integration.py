"""
Integration tests for HR System API.
"""
import pytest
from httpx import AsyncClient

from app.models.employee import Employee
from app.models.user import User


class TestAuthFlow:
    """Test authentication flow."""

    @pytest.mark.asyncio
    async def test_login_success(self, async_client: AsyncClient, test_user: User):
        """Test successful login."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": "testuser",
                "password": "testpass123"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["username"] == "testuser"

    @pytest.mark.asyncio
    async def test_login_failure(self, async_client: AsyncClient):
        """Test login with wrong credentials."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": "wronguser",
                "password": "wrongpass"
            }
        )

        assert response.status_code == 401


class TestEmployeeFlow:
    """Test employee management flow."""

    @pytest.mark.asyncio
    async def test_create_employee(
        self,
        async_client: AsyncClient,
        test_admin: User
    ):
        """Test creating an employee."""
        # First login
        login_response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": "admin",
                "password": "adminpass123"
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        # Create employee
        employee_data = {
            "name": "李四",
            "id_card": "110101199002022345",
            "contact": "13900139000",
            "email": "lisi@example.com",
            "company": "科技有限公司",
            "dept": "技术部",
            "position": "软件工程师",
            "base_salary": "12000.00",
            "entry_date": "2024-01-15",
            "status": "active"
        }

        response = await async_client.post(
            "/api/v1/employees/",
            json=employee_data,
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "李四"
        assert data["employee_number"] is not None

    @pytest.mark.asyncio
    async def test_list_employees(
        self,
        async_client: AsyncClient,
        test_employee: Employee,
        test_admin: User
    ):
        """Test listing employees."""
        # Login
        login_response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": "admin",
                "password": "adminpass123"
            }
        )
        token = login_response.json()["access_token"]

        # List employees
        response = await async_client.get(
            "/api/v1/employees/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1


class TestSalaryCalculation:
    """Test salary calculation functionality."""

    @pytest.mark.asyncio
    async def test_calculate_salary_preview(
        self,
        async_client: AsyncClient,
        test_employee: Employee,
        test_admin: User
    ):
        """Test salary calculation preview."""
        # Login
        login_response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": "admin",
                "password": "adminpass123"
            }
        )
        token = login_response.json()["access_token"]

        # Calculate salary preview
        calculation_data = {
            "employee_id": test_employee.id,
            "year_month": "2024-01",
            "base_salary": "15000.00",
            "post_salary": "3000.00",
            "performance": "2000.00",
            "full_attendance_bonus": "500.00",
            "social_insurance": "2000.00",
            "housing_fund": "1500.00"
        }

        response = await async_client.post(
            "/api/v1/salaries/calculate-preview",
            json=calculation_data,
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["employee_id"] == test_employee.id
        assert data["year_month"] == "2024-01"
        assert data["gross_salary"] > 0
        assert data["net_salary"] > 0
        assert "breakdown" in data


class TestTaxCalculation:
    """Test tax calculation specifically."""

    def test_tax_calculation_below_threshold(self):
        """Test tax is 0 when income is below threshold."""
        from app.services.salary_calculation import salary_calculation_service

        tax = salary_calculation_service.calculate_tax(Decimal("0"))
        assert tax == Decimal("0.00")

    def test_tax_calculation_first_bracket(self):
        """Test tax in first bracket (3%)."""
        from app.services.salary_calculation import salary_calculation_service

        # Taxable income = 3000, should be 3000 * 0.03 = 90
        tax = salary_calculation_service.calculate_tax(Decimal("3000"))
        assert tax == Decimal("90.00")

    def test_tax_calculation_second_bracket(self):
        """Test tax in second bracket (10%)."""
        from app.services.salary_calculation import salary_calculation_service

        # Taxable income = 5000
        # 3000 * 0.03 + 2000 * 0.10 = 90 + 200 = 290
        # Using quick calculation: 5000 * 0.10 - 210 = 290
        tax = salary_calculation_service.calculate_tax(Decimal("5000"))
        assert tax == Decimal("290.00")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
