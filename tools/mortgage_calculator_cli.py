#!/usr/bin/env python3
"""
房贷计算器命令行工具

使用示例:
    python mortgage_calculator_cli.py
    python mortgage_calculator_cli.py --principal 1000000 --rate 4.9 --years 30
"""

import argparse
import sys
from pathlib import Path

# 添加父目录到路径，以便导入mortgage_calculator模块
sys.path.insert(0, str(Path(__file__).parent.parent))

from mortgage_calculator import MortgageCalculator, PaymentMethod

try:
    from tabulate import tabulate
    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False


def format_currency(amount: float) -> str:
    """格式化货币显示"""
    return f"¥{amount:,.2f}"


def print_separator(char="-", length=80):
    """打印分隔线"""
    print(char * length)


def print_calculation_result(result: dict, title: str):
    """打印计算结果"""
    print_separator("=")
    print(f"{title}")
    print_separator("=")
    print(f"还款方式: {result['method']}")

    if 'monthly_payment' in result:
        # 等额本息
        print(f"每月月供: {format_currency(result['monthly_payment'])}")
    else:
        # 等额本金
        print(f"首月月供: {format_currency(result['first_month_payment'])}")
        print(f"末月月供: {format_currency(result['last_month_payment'])}")
        print(f"每月递减: {format_currency(result['monthly_decrease'])}")

    print(f"总还款额: {format_currency(result['total_payment'])}")
    print(f"总利息: {format_currency(result['total_interest'])}")
    print_separator("=")
    print()


def print_payment_schedule(schedule: list, max_rows: int = 12):
    """打印还款计划表"""
    print_separator("=")
    print("还款计划表（前{}个月）".format(min(max_rows, len(schedule))))
    print_separator("=")

    if HAS_TABULATE:
        headers = ["期数", "月供", "本金", "利息", "剩余本金"]
        table_data = []
        for i, item in enumerate(schedule[:max_rows]):
            table_data.append([
                item['month'],
                format_currency(item['payment']),
                format_currency(item['principal']),
                format_currency(item['interest']),
                format_currency(item['remaining'])
            ])

        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    else:
        # 如果没有tabulate，使用简单格式
        print(f"{'期数':>6} {'月供':>15} {'本金':>15} {'利息':>15} {'剩余本金':>15}")
        print_separator()
        for item in schedule[:max_rows]:
            print(f"{item['month']:>6} "
                  f"{format_currency(item['payment']):>15} "
                  f"{format_currency(item['principal']):>15} "
                  f"{format_currency(item['interest']):>15} "
                  f"{format_currency(item['remaining']):>15}")

    print_separator("=")
    print()


def print_comparison(comparison: dict):
    """打印两种还款方式的对比"""
    print_separator("=")
    print("还款方式对比")
    print_separator("=")

    equal_payment = comparison['equal_payment']
    equal_principal = comparison['equal_principal']

    if HAS_TABULATE:
        headers = ["项目", "等额本息", "等额本金", "差异"]
        table_data = [
            ["固定月供", format_currency(equal_payment['monthly_payment']), "-", "-"],
            ["首月月供", format_currency(equal_payment['monthly_payment']),
             format_currency(equal_principal['first_month_payment']),
             format_currency(equal_principal['first_month_payment'] - equal_payment['monthly_payment'])],
            ["末月月供", format_currency(equal_payment['monthly_payment']),
             format_currency(equal_principal['last_month_payment']),
             format_currency(equal_principal['last_month_payment'] - equal_payment['monthly_payment'])],
            ["总还款额", format_currency(equal_payment['total_payment']),
             format_currency(equal_principal['total_payment']),
             format_currency(equal_payment['total_payment'] - equal_principal['total_payment'])],
            ["总利息", format_currency(equal_payment['total_interest']),
             format_currency(equal_principal['total_interest']),
             format_currency(comparison['interest_difference'])]
        ]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    else:
        print(f"{'项目':<15} {'等额本息':>15} {'等额本金':>15} {'差异':>15}")
        print_separator()
        print(f"{'固定月供':<15} {format_currency(equal_payment['monthly_payment']):>15} {'-':>15} {'-':>15}")
        print(f"{'首月月供':<15} {format_currency(equal_payment['monthly_payment']):>15} "
              f"{format_currency(equal_principal['first_month_payment']):>15} "
              f"{format_currency(equal_principal['first_month_payment'] - equal_payment['monthly_payment']):>15}")
        print(f"{'总还款额':<15} {format_currency(equal_payment['total_payment']):>15} "
              f"{format_currency(equal_principal['total_payment']):>15} "
              f"{format_currency(equal_payment['total_payment'] - equal_principal['total_payment']):>15}")
        print(f"{'总利息':<15} {format_currency(equal_payment['total_interest']):>15} "
              f"{format_currency(equal_principal['total_interest']):>15} "
              f"{format_currency(comparison['interest_difference']):>15}")

    print_separator("=")
    print("\n" + comparison['recommendation'])
    print()


def interactive_mode():
    """交互式输入模式"""
    print("=" * 80)
    print(" " * 30 + "房贷计算器")
    print("=" * 80)
    print()

    try:
        principal = float(input("请输入贷款本金（元）: "))
        annual_rate = float(input("请输入年利率（%，如4.9表示4.9%）: "))
        years = int(input("请输入贷款年限: "))
    except ValueError:
        print("错误: 输入格式不正确，请输入有效的数字")
        sys.exit(1)

    return principal, annual_rate, years


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='房贷计算器 - 支持等额本息和等额本金两种还款方式',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  交互式模式:
    python mortgage_calculator_cli.py

  命令行参数模式:
    python mortgage_calculator_cli.py --principal 1000000 --rate 4.9 --years 30

  仅计算等额本息:
    python mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --method equal_payment

  显示还款计划:
    python mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --schedule 24
        """
    )

    parser.add_argument('-p', '--principal', type=float,
                        help='贷款本金（元）')
    parser.add_argument('-r', '--rate', type=float,
                        help='年利率（百分比，如4.9表示4.9%%）')
    parser.add_argument('-y', '--years', type=int,
                        help='贷款年限')
    parser.add_argument('-m', '--method', choices=['equal_payment', 'equal_principal', 'compare'],
                        default='compare',
                        help='还款方式: equal_payment(等额本息), equal_principal(等额本金), compare(对比两种方式，默认)')
    parser.add_argument('-s', '--schedule', type=int, metavar='N',
                        help='显示前N个月的还款计划')

    args = parser.parse_args()

    # 如果没有提供参数，使用交互式模式
    if args.principal is None or args.rate is None or args.years is None:
        principal, annual_rate, years = interactive_mode()
    else:
        principal = args.principal
        annual_rate = args.rate
        years = args.years

    # 验证输入
    if principal <= 0:
        print("错误: 贷款本金必须大于0")
        sys.exit(1)
    if annual_rate < 0:
        print("错误: 年利率不能为负数")
        sys.exit(1)
    if years <= 0:
        print("错误: 贷款年限必须大于0")
        sys.exit(1)

    # 创建计算器实例
    calculator = MortgageCalculator(principal, annual_rate, years)

    # 显示输入信息
    print()
    print_separator("=")
    print("贷款信息")
    print_separator("=")
    print(f"贷款本金: {format_currency(principal)}")
    print(f"年利率: {annual_rate}%")
    print(f"贷款年限: {years}年 ({years * 12}个月)")
    print_separator("=")
    print()

    # 根据选择的方法进行计算
    if args.method == 'compare':
        comparison = calculator.compare_methods()
        print_comparison(comparison)

        # 如果指定了还款计划，显示两种方式的还款计划
        if args.schedule:
            schedule_equal_payment = calculator.generate_payment_schedule(
                PaymentMethod.EQUAL_PAYMENT, args.schedule
            )
            print("等额本息还款计划:")
            print_payment_schedule(schedule_equal_payment, args.schedule)

            schedule_equal_principal = calculator.generate_payment_schedule(
                PaymentMethod.EQUAL_PRINCIPAL, args.schedule
            )
            print("等额本金还款计划:")
            print_payment_schedule(schedule_equal_principal, args.schedule)

    elif args.method == 'equal_payment':
        result = calculator.calculate_equal_payment()
        print_calculation_result(result, "等额本息还款方式")

        if args.schedule:
            schedule = calculator.generate_payment_schedule(PaymentMethod.EQUAL_PAYMENT, args.schedule)
            print_payment_schedule(schedule, args.schedule)

    else:  # equal_principal
        result = calculator.calculate_equal_principal()
        print_calculation_result(result, "等额本金还款方式")

        if args.schedule:
            schedule = calculator.generate_payment_schedule(PaymentMethod.EQUAL_PRINCIPAL, args.schedule)
            print_payment_schedule(schedule, args.schedule)

    # 提示信息
    if not HAS_TABULATE:
        print("提示: 安装 'tabulate' 库可以获得更好的表格显示效果")
        print("安装命令: pip install tabulate")
        print()


if __name__ == '__main__':
    main()
