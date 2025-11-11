"""
房贷计算器核心模块

提供两种还款方式的计算：
1. 等额本息 (Equal Principal and Interest)
2. 等额本金 (Equal Principal)
"""

from enum import Enum
from typing import List, Dict, Tuple


class PaymentMethod(Enum):
    """还款方式枚举"""
    EQUAL_PAYMENT = "等额本息"  # Equal principal and interest
    EQUAL_PRINCIPAL = "等额本金"  # Equal principal


class MortgageCalculator:
    """房贷计算器类"""

    def __init__(self, principal: float, annual_rate: float, years: int):
        """
        初始化房贷计算器

        Args:
            principal: 贷款本金（元）
            annual_rate: 年利率（百分比，如 4.9 表示 4.9%）
            years: 贷款年限
        """
        self.principal = principal
        self.annual_rate = annual_rate
        self.years = years
        self.months = years * 12
        self.monthly_rate = annual_rate / 100 / 12  # 月利率

    def calculate_equal_payment(self) -> Dict:
        """
        计算等额本息还款

        每月还款额固定，包含本金和利息
        计算公式: 月还款额 = 本金 × 月利率 × (1 + 月利率)^还款月数 / [(1 + 月利率)^还款月数 - 1]

        Returns:
            包含月供、总还款额、总利息等信息的字典
        """
        if self.monthly_rate == 0:
            # 利率为0的特殊情况
            monthly_payment = self.principal / self.months
            total_payment = self.principal
            total_interest = 0
        else:
            # 等额本息公式
            monthly_payment = (self.principal * self.monthly_rate *
                             pow(1 + self.monthly_rate, self.months) /
                             (pow(1 + self.monthly_rate, self.months) - 1))
            total_payment = monthly_payment * self.months
            total_interest = total_payment - self.principal

        return {
            'method': PaymentMethod.EQUAL_PAYMENT.value,
            'monthly_payment': monthly_payment,
            'total_payment': total_payment,
            'total_interest': total_interest,
            'first_month_payment': monthly_payment,
            'last_month_payment': monthly_payment
        }

    def calculate_equal_principal(self) -> Dict:
        """
        计算等额本金还款

        每月偿还相同本金，利息逐月递减
        计算公式:
        - 每月本金 = 总本金 / 还款月数
        - 每月利息 = 剩余本金 × 月利率
        - 每月还款 = 每月本金 + 每月利息

        Returns:
            包含首月月供、末月月供、总还款额、总利息等信息的字典
        """
        monthly_principal = self.principal / self.months

        # 计算首月还款（最高）
        first_month_interest = self.principal * self.monthly_rate
        first_month_payment = monthly_principal + first_month_interest

        # 计算末月还款（最低）
        last_month_interest = monthly_principal * self.monthly_rate
        last_month_payment = monthly_principal + last_month_interest

        # 计算总利息
        # 总利息 = (贷款本金 × 月利率 × 还款月数 + 1) / 2
        total_interest = (self.principal * self.monthly_rate * (self.months + 1)) / 2
        total_payment = self.principal + total_interest

        return {
            'method': PaymentMethod.EQUAL_PRINCIPAL.value,
            'monthly_principal': monthly_principal,
            'total_payment': total_payment,
            'total_interest': total_interest,
            'first_month_payment': first_month_payment,
            'last_month_payment': last_month_payment,
            'monthly_decrease': monthly_principal * self.monthly_rate  # 每月递减额
        }

    def generate_payment_schedule(self, method: PaymentMethod, num_months: int = None) -> List[Dict]:
        """
        生成还款计划表

        Args:
            method: 还款方式
            num_months: 要生成的月数，默认为全部月数

        Returns:
            还款计划列表，每个元素包含月份、月供、本金、利息、剩余本金
        """
        if num_months is None:
            num_months = self.months
        else:
            num_months = min(num_months, self.months)

        schedule = []
        remaining_principal = self.principal

        if method == PaymentMethod.EQUAL_PAYMENT:
            # 等额本息
            result = self.calculate_equal_payment()
            monthly_payment = result['monthly_payment']

            for month in range(1, num_months + 1):
                monthly_interest = remaining_principal * self.monthly_rate
                monthly_principal = monthly_payment - monthly_interest
                remaining_principal -= monthly_principal

                schedule.append({
                    'month': month,
                    'payment': monthly_payment,
                    'principal': monthly_principal,
                    'interest': monthly_interest,
                    'remaining': max(0, remaining_principal)  # 防止浮点数误差导致负数
                })

        else:  # EQUAL_PRINCIPAL
            # 等额本金
            monthly_principal = self.principal / self.months

            for month in range(1, num_months + 1):
                monthly_interest = remaining_principal * self.monthly_rate
                monthly_payment = monthly_principal + monthly_interest
                remaining_principal -= monthly_principal

                schedule.append({
                    'month': month,
                    'payment': monthly_payment,
                    'principal': monthly_principal,
                    'interest': monthly_interest,
                    'remaining': max(0, remaining_principal)
                })

        return schedule

    def compare_methods(self) -> Dict:
        """
        比较两种还款方式

        Returns:
            包含两种方式对比信息的字典
        """
        equal_payment = self.calculate_equal_payment()
        equal_principal = self.calculate_equal_principal()

        return {
            'equal_payment': equal_payment,
            'equal_principal': equal_principal,
            'interest_difference': equal_payment['total_interest'] - equal_principal['total_interest'],
            'recommendation': self._get_recommendation(equal_payment, equal_principal)
        }

    def _get_recommendation(self, equal_payment: Dict, equal_principal: Dict) -> str:
        """
        根据计算结果提供建议

        Args:
            equal_payment: 等额本息结果
            equal_principal: 等额本金结果

        Returns:
            建议文本
        """
        interest_diff = equal_payment['total_interest'] - equal_principal['total_interest']

        recommendation = []
        recommendation.append(f"等额本金比等额本息节省利息: ¥{interest_diff:,.2f}")
        recommendation.append(f"等额本金首月还款: ¥{equal_principal['first_month_payment']:,.2f}")
        recommendation.append(f"等额本息固定月供: ¥{equal_payment['monthly_payment']:,.2f}")
        recommendation.append("\n建议:")
        recommendation.append("- 如果当前收入较高，希望节省利息，选择等额本金")
        recommendation.append("- 如果希望月供固定，便于规划支出，选择等额本息")

        return "\n".join(recommendation)
