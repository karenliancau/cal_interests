# 房贷计算器 (Mortgage Calculator)

一个功能完整的房贷计算工具，支持**等额本息**和**等额本金**两种还款方式的计算与对比。

## 功能特点

- ✅ **等额本息计算**: 每月还款额固定
- ✅ **等额本金计算**: 每月还款本金固定，利息递减
- ✅ **还款方式对比**: 直观对比两种还款方式的差异
- ✅ **还款计划表**: 详细的月度还款明细
- ✅ **命令行工具**: 支持交互式和参数化两种使用方式
- ✅ **精确计算**: 使用标准金融计算公式

## 安装

### 克隆仓库
```bash
git clone <repository-url>
cd cal_interests
```

### 安装依赖
```bash
pip install -r requirements.txt
```

推荐安装 `tabulate` 以获得更好的表格显示效果：
```bash
pip install tabulate
```

## 使用方法

### 1. 命令行工具（推荐）

#### 交互式模式
```bash
python tools/mortgage_calculator_cli.py
```

运行后会提示输入：
- 贷款本金（元）
- 年利率（%）
- 贷款年限

#### 命令行参数模式

基本使用：
```bash
python tools/mortgage_calculator_cli.py --principal 1000000 --rate 4.9 --years 30
```

简写形式：
```bash
python tools/mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30
```

#### 高级选项

**仅计算等额本息：**
```bash
python tools/mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --method equal_payment
```

**仅计算等额本金：**
```bash
python tools/mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --method equal_principal
```

**显示还款计划（前24个月）：**
```bash
python tools/mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --schedule 24
```

**对比两种方式并显示还款计划：**
```bash
python tools/mortgage_calculator_cli.py -p 1000000 -r 4.9 -y 30 --method compare --schedule 12
```

### 2. 作为Python模块使用

```python
from mortgage_calculator import MortgageCalculator, PaymentMethod

# 创建计算器实例
# 参数: 本金100万，年利率4.9%，贷款30年
calculator = MortgageCalculator(
    principal=1000000,
    annual_rate=4.9,
    years=30
)

# 计算等额本息
equal_payment = calculator.calculate_equal_payment()
print(f"月供: ¥{equal_payment['monthly_payment']:,.2f}")
print(f"总利息: ¥{equal_payment['total_interest']:,.2f}")

# 计算等额本金
equal_principal = calculator.calculate_equal_principal()
print(f"首月月供: ¥{equal_principal['first_month_payment']:,.2f}")
print(f"总利息: ¥{equal_principal['total_interest']:,.2f}")

# 对比两种方式
comparison = calculator.compare_methods()
print(f"利息差异: ¥{comparison['interest_difference']:,.2f}")

# 生成还款计划（前12个月）
schedule = calculator.generate_payment_schedule(
    PaymentMethod.EQUAL_PAYMENT,
    num_months=12
)
for month_data in schedule:
    print(f"第{month_data['month']}月: "
          f"月供¥{month_data['payment']:,.2f}, "
          f"本金¥{month_data['principal']:,.2f}, "
          f"利息¥{month_data['interest']:,.2f}")
```

## 计算公式

### 等额本息 (Equal Principal and Interest)

每月还款额固定，包含本金和利息。

**月还款额计算公式：**
```
月还款额 = 本金 × 月利率 × (1 + 月利率)^还款月数 / [(1 + 月利率)^还款月数 - 1]
```

其中：
- 月利率 = 年利率 / 12
- 还款月数 = 贷款年限 × 12

**特点：**
- ✓ 每月还款额固定，便于财务规划
- ✓ 前期还款中利息占比高，本金占比低
- ✓ 总利息相对较高

### 等额本金 (Equal Principal)

每月偿还相同本金，利息逐月递减。

**计算公式：**
```
每月本金 = 总本金 / 还款月数
每月利息 = 剩余本金 × 月利率
每月还款 = 每月本金 + 每月利息
```

**总利息计算：**
```
总利息 = 本金 × 月利率 × (还款月数 + 1) / 2
```

**特点：**
- ✓ 总利息较少
- ✓ 前期还款压力大
- ✓ 每月还款额递减

## 示例输出

### 对比模式输出示例

```
================================================================================
贷款信息
================================================================================
贷款本金: ¥1,000,000.00
年利率: 4.9%
贷款年限: 30年 (360个月)
================================================================================

================================================================================
还款方式对比
================================================================================
┌────────┬───────────────┬───────────────┬───────────────┐
│ 项目   │ 等额本息      │ 等额本金      │ 差异          │
├────────┼───────────────┼───────────────┼───────────────┤
│ 固定月供│ ¥5,307.27     │ -             │ -             │
│ 首月月供│ ¥5,307.27     │ ¥6,861.11     │ ¥1,553.84     │
│ 末月月供│ ¥5,307.27     │ ¥2,788.66     │ ¥-2,518.61    │
│ 总还款额│ ¥1,910,616.19 │ ¥1,737,041.67 │ ¥173,574.52   │
│ 总利息  │ ¥910,616.19   │ ¥737,041.67   │ ¥173,574.52   │
└────────┴───────────────┴───────────────┴───────────────┘

等额本金比等额本息节省利息: ¥173,574.52
等额本金首月还款: ¥6,861.11
等额本息固定月供: ¥5,307.27

建议:
- 如果当前收入较高，希望节省利息，选择等额本金
- 如果希望月供固定，便于规划支出，选择等额本息
```

## 测试

运行单元测试：
```bash
python tests/test_calculator.py
```

测试内容包括：
- 等额本息计算验证
- 等额本金计算验证
- 两种方式对比验证
- 还款计划生成验证
- 边界情况测试（如零利率）

## 项目结构

```
cal_interests/
├── README.md                          # 项目文档
├── requirements.txt                   # Python依赖
├── .gitignore                         # Git忽略文件
├── mortgage_calculator/               # 核心计算模块
│   ├── __init__.py                    # 模块初始化
│   └── calculator.py                  # 计算器核心逻辑
├── tools/                             # 命令行工具
│   └── mortgage_calculator_cli.py     # CLI工具
└── tests/                             # 测试文件
    └── test_calculator.py             # 单元测试
```

## API 参考

### MortgageCalculator 类

#### 初始化
```python
MortgageCalculator(principal: float, annual_rate: float, years: int)
```

**参数：**
- `principal`: 贷款本金（元）
- `annual_rate`: 年利率（百分比，如 4.9 表示 4.9%）
- `years`: 贷款年限

#### 方法

##### calculate_equal_payment()
计算等额本息还款。

**返回：** 包含以下字段的字典
- `method`: 还款方式名称
- `monthly_payment`: 每月还款额
- `total_payment`: 总还款额
- `total_interest`: 总利息

##### calculate_equal_principal()
计算等额本金还款。

**返回：** 包含以下字段的字典
- `method`: 还款方式名称
- `monthly_principal`: 每月本金
- `first_month_payment`: 首月还款额
- `last_month_payment`: 末月还款额
- `monthly_decrease`: 每月递减额
- `total_payment`: 总还款额
- `total_interest`: 总利息

##### generate_payment_schedule(method: PaymentMethod, num_months: int = None)
生成还款计划表。

**参数：**
- `method`: 还款方式（PaymentMethod.EQUAL_PAYMENT 或 PaymentMethod.EQUAL_PRINCIPAL）
- `num_months`: 要生成的月数（可选，默认为全部月数）

**返回：** 还款计划列表，每个元素包含：
- `month`: 期数
- `payment`: 月供
- `principal`: 本金
- `interest`: 利息
- `remaining`: 剩余本金

##### compare_methods()
对比两种还款方式。

**返回：** 包含两种方式详细对比的字典

## 常见问题

### Q: 等额本息和等额本金哪个更好？

A: 没有绝对的"更好"，取决于你的财务状况：

- **选择等额本息**，如果：
  - 希望每月还款额固定，便于做财务规划
  - 当前收入有限，希望减轻前期还款压力
  - 计划提前还款（总利息差异会缩小）

- **选择等额本金**，如果：
  - 当前收入较高，能承受前期较高的还款额
  - 希望节省总利息支出
  - 计划长期持有贷款

### Q: 计算结果与银行略有差异？

A: 可能的原因：
1. 银行可能采用不同的计息规则（如按月计息 vs 按日计息）
2. 首月还款可能按实际天数计算
3. 浮点数计算精度差异

本工具使用标准的金融计算公式，结果应与大多数银行计算器基本一致。

### Q: 如何理解"每月递减额"？

A: 在等额本金还款方式下，每月还款额会递减。递减的金额等于：
```
每月递减额 = 每月本金 × 月利率
```

例如，如果每月本金为 2,777.78 元，月利率为 0.4083%，则每月递减约 11.34 元。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 作者

Created with ❤️ for better financial planning

---

**免责声明：** 本工具仅供参考，实际贷款请以银行计算结果为准。
