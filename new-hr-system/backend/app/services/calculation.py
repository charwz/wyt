"""
Salary and tax calculation services.
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Tuple

# 2024 China Individual Income Tax brackets
# 应纳税所得额 = 月收入 - 5000起征点 - 五险一金
TAX_BRACKETS = [
    (Decimal("0"), Decimal("3000"), Decimal("0.03"), Decimal("0")),
    (Decimal("3000"), Decimal("12000"), Decimal("0.10"), Decimal("210")),
    (Decimal("12000"), Decimal("25000"), Decimal("0.20"), Decimal("1410")),
    (Decimal("25000"), Decimal("35000"), Decimal("0.25"), Decimal("2660")),
    (Decimal("35000"), Decimal("55000"), Decimal("0.30"), Decimal("4410")),
    (Decimal("55000"), Decimal("80000"), Decimal("0.35"), Decimal("7160")),
    (Decimal("80000"), Decimal("999999999"), Decimal("0.45"), Decimal("15160")),
]

# Social insurance rates (typical rates, may vary by city)
# 社保公积金缴纳比例（以实际城市政策为准）
SOCIAL_INSURANCE_RATES = {
    "pension_personal": Decimal("0.08"),      # 养老保险个人 8%
    "pension_company": Decimal("0.16"),      # 养老保险单位 16%
    "medical_personal": Decimal("0.02"),     # 医疗保险个人 2%
    "medical_company": Decimal("0.08"),      # 医疗保险单位 8%
    "unemployment_personal": Decimal("0.005"), # 失业保险个人 0.5%
    "unemployment_company": Decimal("0.005"),  # 失业保险单位 0.5%
    "injury_company": Decimal("0.004"),        # 工伤保险单位 0.4%
    "maternity_company": Decimal("0.008"),     # 生育保险单位 0.8%
    "housing_personal": Decimal("0.07"),       # 公积金个人 7%
    "housing_company": Decimal("0.07"),      # 公积金单位 7%
}

# Tax threshold (起征点)
TAX_THRESHOLD = Decimal("5000")


class CalculationService:
    """Service for salary and tax calculations."""

    @staticmethod
    def round_money(amount: Decimal) -> Decimal:
        """Round money to 2 decimal places."""
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @classmethod
    def calculate_social_insurance(
        cls,
        base_amount: Decimal,
        rates: Dict[str, Decimal] = None
    ) -> Dict[str, Decimal]:
        """
        Calculate social insurance and housing fund.

        Args:
            base_amount: 缴费基数
            rates: 自定义缴费比例，默认使用 SOCIAL_INSURANCE_RATES

        Returns:
            Dictionary with all insurance amounts
        """
        if rates is None:
            rates = SOCIAL_INSURANCE_RATES

        base_amount = cls.round_money(base_amount)

        # Personal contributions
        pension_personal = cls.round_money(base_amount * rates["pension_personal"])
        medical_personal = cls.round_money(base_amount * rates["medical_personal"])
        unemployment_personal = cls.round_money(base_amount * rates["unemployment_personal"])
        housing_personal = cls.round_money(base_amount * rates["housing_personal"])

        # Company contributions
        pension_company = cls.round_money(base_amount * rates["pension_company"])
        medical_company = cls.round_money(base_amount * rates["medical_company"])
        unemployment_company = cls.round_money(base_amount * rates["unemployment_company"])
        injury_company = cls.round_money(base_amount * rates["injury_company"])
        maternity_company = cls.round_money(base_amount * rates["maternity_company"])
        housing_company = cls.round_money(base_amount * rates["housing_company"])

        # Totals
        social_insurance_personal = pension_personal + medical_personal + unemployment_personal
        social_insurance_company = pension_company + medical_company + unemployment_company + injury_company + maternity_company
        housing_fund_personal = housing_personal
        housing_fund_company = housing_company

        total_personal = social_insurance_personal + housing_fund_personal
        total_company = social_insurance_company + housing_fund_company

        return {
            # Personal
            "pension_personal": pension_personal,
            "medical_personal": medical_personal,
            "unemployment_personal": unemployment_personal,
            "housing_personal": housing_personal,
            "social_insurance_personal": social_insurance_personal,
            "housing_fund_personal": housing_fund_personal,
            "total_personal": total_personal,
            # Company
            "pension_company": pension_company,
            "medical_company": medical_company,
            "unemployment_company": unemployment_company,
            "injury_company": injury_company,
            "maternity_company": maternity_company,
            "housing_company": housing_company,
            "social_insurance_company": social_insurance_company,
            "housing_fund_company": housing_fund_company,
            "total_company": total_company,
        }

    @classmethod
    def calculate_tax(
        cls,
        taxable_income: Decimal
    ) -> Tuple[Decimal, Decimal, Decimal]:
        """
        Calculate individual income tax based on 2024 China tax brackets.

        Args:
            taxable_income: 应纳税所得额 = 月收入 - 5000 - 五险一金

        Returns:
            Tuple of (tax_amount, tax_rate, quick_deduction)
        """
        if taxable_income <= 0:
            return Decimal("0"), Decimal("0"), Decimal("0")

        # Find applicable tax bracket
        for low, high, rate, deduction in TAX_BRACKETS:
            if low <= taxable_income <= high:
                tax = taxable_income * rate - deduction
                return cls.round_money(tax), rate, deduction

        # Highest bracket
        _, _, rate, deduction = TAX_BRACKETS[-1]
        tax = taxable_income * rate - deduction
        return cls.round_money(tax), rate, deduction

    @classmethod
    def calculate_salary(
        cls,
        base_salary: Decimal,
        post_salary: Decimal = Decimal("0"),
        performance: Decimal = Decimal("0"),
        commission: Decimal = Decimal("0"),
        allowances: Decimal = Decimal("0"),
        overtime_pay: Decimal = Decimal("0"),
        other_income: Decimal = Decimal("0"),
        absence_deduction: Decimal = Decimal("0"),
        late_deduction: Decimal = Decimal("0"),
        other_deduction: Decimal = Decimal("0"),
        insurance_base: Decimal = None,
        tax_threshold: Decimal = TAX_THRESHOLD,
        custom_rates: Dict[str, Decimal] = None
    ) -> Dict:
        """
        Calculate complete salary including tax and insurance.

        Returns:
            Dictionary with all salary components
        """
        # Use base_salary as insurance base if not specified
        if insurance_base is None:
            insurance_base = base_salary

        # Round all inputs
        base_salary = cls.round_money(base_salary)
        post_salary = cls.round_money(post_salary)
        performance = cls.round_money(performance)
        commission = cls.round_money(commission)
        allowances = cls.round_money(allowances)
        overtime_pay = cls.round_money(overtime_pay)
        other_income = cls.round_money(other_income)
        absence_deduction = cls.round_money(absence_deduction)
        late_deduction = cls.round_money(late_deduction)
        other_deduction = cls.round_money(other_deduction)

        # Calculate insurance
        insurance_result = cls.calculate_social_insurance(
            insurance_base,
            rates=custom_rates
        )

        total_personal_insurance = insurance_result["total_personal"]

        # Calculate gross salary (应发工资)
        gross_salary = (
            base_salary + post_salary + performance + commission +
            allowances + overtime_pay + other_income -
            absence_deduction - late_deduction - other_deduction
        )
        gross_salary = cls.round_money(gross_salary)

        # Calculate taxable income (应纳税所得额)
        taxable_income = gross_salary - tax_threshold - total_personal_insurance
        taxable_income = max(cls.round_money(taxable_income), Decimal("0"))

        # Calculate tax
        tax_amount, tax_rate, quick_deduction = cls.calculate_tax(taxable_income)

        # Calculate net salary (实发工资)
        net_salary = gross_salary - total_personal_insurance - tax_amount
        net_salary = cls.round_money(net_salary)

        return {
            # Income components
            "base_salary": base_salary,
            "post_salary": post_salary,
            "performance": performance,
            "commission": commission,
            "allowances": allowances,
            "overtime_pay": overtime_pay,
            "other_income": other_income,
            # Deductions
            "absence_deduction": absence_deduction,
            "late_deduction": late_deduction,
            "other_deduction": other_deduction,
            # Insurance
            **insurance_result,
            # Tax
            "tax_threshold": tax_threshold,
            "taxable_income": taxable_income,
            "tax_rate": tax_rate,
            "quick_deduction": quick_deduction,
            "tax": tax_amount,
            # Summary
            "gross_salary": gross_salary,
            "net_salary": net_salary,
        }


# Singleton instance
calculation_service = CalculationService()
