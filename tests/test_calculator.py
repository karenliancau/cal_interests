"""
房贷计算器单元测试
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from mortgage_calculator import MortgageCalculator, PaymentMethod


def test_equal_payment():
    """测试等额本息计算"""
    print("测试等额本息计算...")
    calculator = MortgageCalculator(principal=1000000, annual_rate=4.9, years=30)
    result = calculator.calculate_equal_payment()

    print(f"  贷款本金: ¥1,000,000")
    print(f"  年利率: 4.9%")
    print(f"  贷款年限: 30年")
    print(f"  每月月供: ¥{result['monthly_payment']:,.2f}")
    print(f"  总还款额: ¥{result['total_payment']:,.2f}")
    print(f"  总利息: ¥{result['total_interest']:,.2f}")

    # 基本验证
    assert result['monthly_payment'] > 0
    assert result['total_payment'] > calculator.principal
    assert result['total_interest'] > 0
    assert abs(result['total_payment'] - (result['monthly_payment'] * 360)) < 1  # 浮点数误差

    print("  ✓ 等额本息计算测试通过\n")


def test_equal_principal():
    """测试等额本金计算"""
    print("测试等额本金计算...")
    calculator = MortgageCalculator(principal=1000000, annual_rate=4.9, years=30)
    result = calculator.calculate_equal_principal()

    print(f"  贷款本金: ¥1,000,000")
    print(f"  年利率: 4.9%")
    print(f"  贷款年限: 30年")
    print(f"  首月月供: ¥{result['first_month_payment']:,.2f}")
    print(f"  末月月供: ¥{result['last_month_payment']:,.2f}")
    print(f"  总还款额: ¥{result['total_payment']:,.2f}")
    print(f"  总利息: ¥{result['total_interest']:,.2f}")

    # 基本验证
    assert result['first_month_payment'] > result['last_month_payment']
    assert result['total_payment'] > calculator.principal
    assert result['total_interest'] > 0
    assert result['monthly_principal'] == calculator.principal / calculator.months

    print("  ✓ 等额本金计算测试通过\n")


def test_comparison():
    """测试两种还款方式对比"""
    print("测试两种还款方式对比...")
    calculator = MortgageCalculator(principal=1000000, annual_rate=4.9, years=30)
    comparison = calculator.compare_methods()

    equal_payment = comparison['equal_payment']
    equal_principal = comparison['equal_principal']

    print(f"  等额本息总利息: ¥{equal_payment['total_interest']:,.2f}")
    print(f"  等额本金总利息: ¥{equal_principal['total_interest']:,.2f}")
    print(f"  利息差异: ¥{comparison['interest_difference']:,.2f}")

    # 验证等额本金的总利息应该少于等额本息
    assert equal_principal['total_interest'] < equal_payment['total_interest']
    assert comparison['interest_difference'] > 0

    print("  ✓ 还款方式对比测试通过\n")


def test_payment_schedule():
    """测试还款计划生成"""
    print("测试还款计划生成...")
    calculator = MortgageCalculator(principal=1000000, annual_rate=4.9, years=30)

    # 测试等额本息还款计划
    schedule_ep = calculator.generate_payment_schedule(PaymentMethod.EQUAL_PAYMENT, 12)
    assert len(schedule_ep) == 12
    assert schedule_ep[0]['month'] == 1
    assert schedule_ep[0]['remaining'] < calculator.principal

    # 测试等额本金还款计划
    schedule_epr = calculator.generate_payment_schedule(PaymentMethod.EQUAL_PRINCIPAL, 12)
    assert len(schedule_epr) == 12
    assert schedule_epr[0]['month'] == 1
    # 等额本金每月还款应该递减
    assert schedule_epr[0]['payment'] > schedule_epr[-1]['payment']

    print(f"  生成12个月还款计划")
    print(f"  等额本息第1月月供: ¥{schedule_ep[0]['payment']:,.2f}")
    print(f"  等额本金第1月月供: ¥{schedule_epr[0]['payment']:,.2f}")
    print(f"  等额本金第12月月供: ¥{schedule_epr[-1]['payment']:,.2f}")

    print("  ✓ 还款计划生成测试通过\n")


def test_zero_rate():
    """测试零利率情况"""
    print("测试零利率情况...")
    calculator = MortgageCalculator(principal=1000000, annual_rate=0, years=30)
    result = calculator.calculate_equal_payment()

    expected_monthly = 1000000 / 360
    print(f"  零利率月供: ¥{result['monthly_payment']:,.2f}")
    print(f"  预期月供: ¥{expected_monthly:,.2f}")
    print(f"  总利息: ¥{result['total_interest']:,.2f}")

    assert abs(result['monthly_payment'] - expected_monthly) < 0.01
    assert result['total_interest'] == 0

    print("  ✓ 零利率测试通过\n")


def run_all_tests():
    """运行所有测试"""
    print("=" * 80)
    print(" " * 30 + "开始运行测试")
    print("=" * 80)
    print()

    try:
        test_equal_payment()
        test_equal_principal()
        test_comparison()
        test_payment_schedule()
        test_zero_rate()

        print("=" * 80)
        print(" " * 30 + "所有测试通过! ✓")
        print("=" * 80)
        return True

    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
