"""
Tests for salary calculation service.
"""
from decimal import Decimal

import pytest

from app.services.salary_calculation import (
    TAX_THRESHOLD,
    salary_calculation_service,
)


class TestTaxCalculation:
    """Test tax calculation functionality."""

    def test_tax_below_threshold(self):
        """Test tax is 0 when income is below threshold."""
        # Taxable income = 0, tax should be 0
        tax = salary_calculation_service.calculate_tax(Decimal("0"))
        assert tax == Decimal("0.00")

    def test_tax_at_threshold(self):
        """Test tax at the threshold boundary."""
        # Just above threshold, first bracket (3%)
        # Taxable income = 3000, tax = 3000 * 0.03 = 90
        tax = salary_calculation_service.calculate_tax(Decimal("3000"))
        assert tax == Decimal("90.00")

    def test_tax_first_bracket(self):
        """Test tax in first bracket (3%)."""
        # Taxable income = 1000, tax = 1000 * 0.03 = 30
        tax = salary_calculation_service.calculate_tax(Decimal("1000"))
        assert tax == Decimal("30.00")

    def test_tax_second_bracket(self):
        """Test tax in second bracket (10%)."""
        # Taxable income = 5000
        # First 3000: 3000 * 0.03 = 90
        # Remaining 2000: 2000 * 0.10 = 200
        # Total: 290, minus quick deduction: 290 - 210 = 80
        # Actually: 5000 * 0.10 - 210 = 290
        tax = salary_calculation_service.calculate_tax(Decimal("5000"))
        expected = Decimal("5000") * Decimal("0.10") - Decimal("210")
        assert tax == expected.quantize(Decimal("0.01"))

    def test_tax_high_income(self):
        """Test tax for high income (45% bracket)."""
        # Taxable income = 100000 (should be in highest bracket)
        tax = salary_calculation_service.calculate_tax(Decimal("100000"))
        # Verify tax is substantial
        assert tax > Decimal("20000")


class TestSalaryCalculation:
    """Test complete salary calculation."""

    def test_basic_salary_calculation(self):
        """Test basic salary calculation with no deductions."""
        result = salary_calculation_service.calculate_salary(
            base_salary=Decimal("10000"),
            social_insurance=Decimal("1000"),
            housing_fund=Decimal("500"),
        )

        # Verify calculations
        assert result["gross_salary"] == Decimal("10000.00")
        assert result["taxable_income"] == Decimal("3500.00")  # 10000 - 1000 - 500 - 5000
        assert result["tax"] == Decimal("105.00")  # 3500 * 0.03
        assert result["total_deduction"] == Decimal("1605.00")  # 1000 + 500 + 105
        assert result["net_salary"] == Decimal("8395.00")  # 10000 - 1605

    def test_salary_with_performance_bonus(self):
        """Test salary calculation with performance and bonus."""
        result = salary_calculation_service.calculate_salary(
            base_salary=Decimal("12000"),
            post_salary=Decimal("3000"),
            performance=Decimal("2000"),
            full_attendance_bonus=Decimal("500"),
            social_insurance=Decimal("2000"),
            housing_fund=Decimal("1500"),
        )

        # Gross salary = 12000 + 3000 + 2000 + 500 = 17500
        assert result["gross_salary"] == Decimal("17500.00")
        # Net salary should be positive
        assert result["net_salary"] > 0

    def test_salary_with_deductions(self):
        """Test salary calculation with attendance deductions."""
        result = salary_calculation_service.calculate_salary(
            base_salary=Decimal("10000"),
            absence_deduction=Decimal("500"),
            leave_deduction=Decimal("300"),
            late_deduction=Decimal("100"),
            social_insurance=Decimal("1000"),
            housing_fund=Decimal("500"),
        )

        # Total attendance deductions = 500 + 300 + 100 = 900
        # Gross salary = 10000 - 900 = 9100
        assert result["gross_salary"] == Decimal("9100.00")

    def test_zero_income(self):
        """Test salary calculation with zero income."""
        result = salary_calculation_service.calculate_salary()

        assert result["gross_salary"] == Decimal("0.00")
        assert result["taxable_income"] == Decimal("0.00")
        assert result["tax"] == Decimal("0.00")
        assert result["total_deduction"] == Decimal("0.00")
        assert result["net_salary"] == Decimal("0.00")


class TestTaxBrackets:
    """Test various tax brackets."""

    def test_first_bracket_boundary(self):
        """Test first bracket upper boundary (3000)."""
        tax = salary_calculation_service.calculate_tax(Decimal("3000"))
        # 3000 * 0.03 = 90
        assert tax == Decimal("90.00")

    def test_second_bracket_lower(self):
        """Test second bracket lower boundary (3001)."""
        tax = salary_calculation_service.calculate_tax(Decimal("3001"))
        # Should be in second bracket
        # 3001 * 0.10 - 210 = 90.1
        assert tax > Decimal("90.00")

    def test_second_bracket_upper(self):
        """Test second bracket upper boundary (12000)."""
        tax = salary_calculation_service.calculate_tax(Decimal("12000"))
        # 12000 * 0.10 - 210 = 990
        assert tax == Decimal("990.00")


# ============== Integration Tests ==============

class TestSalaryWorkflow:
    """Test complete salary workflow."""

    def test_complete_salary_calculation(self):
        """Test a complete salary calculation scenario."""
        result = salary_calculation_service.calculate_salary(
            base_salary=Decimal("15000"),
            post_salary=Decimal("5000"),
            performance=Decimal("3000"),
            full_attendance_bonus=Decimal("1000"),
            allowance=Decimal("2000"),
            absence_deduction=Decimal("500"),
            social_insurance=Decimal("2500"),
            housing_fund=Decimal("2000"),
        )

        # Verify gross salary
        expected_gross = Decimal("15000") + Decimal("5000") + Decimal("3000") + Decimal("1000") + Decimal("2000") - Decimal("500")
        assert result["gross_salary"] == expected_gross

        # Verify net salary is positive
        assert result["net_salary"] > 0

        # Verify tax is reasonable
        assert result["tax"] >= 0

        # Verify total deductions equal sum of all deductions
        expected_total_deduction = (
            result["breakdown"]["deductions"]["attendance"]["total"] +
            result["breakdown"]["deductions"]["insurance"]["total"] +
            result["tax"]
        )
        assert result["total_deduction"] == expected_total_deduction


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
