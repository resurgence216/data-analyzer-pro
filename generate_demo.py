"""
生成演示数据：一份模拟的电商销售数据，用于测试分析器
"""
import pandas as pd
import numpy as np

np.random.seed(42)
n = 500

# 模拟电商销售数据
data = {
    "订单日期": pd.date_range("2025-01-01", periods=n, freq="D"),
    "商品类别": np.random.choice(["电子产品", "服装", "食品", "家居", "运动户外"], n, p=[0.3, 0.25, 0.2, 0.15, 0.1]),
    "单价": np.round(np.random.normal(200, 80, n), 2),
    "销量": np.random.randint(1, 50, n),
    "折扣率": np.round(np.random.uniform(0, 0.4, n), 2),
    "客户评分": np.round(np.random.normal(4.2, 0.8, n), 1),
    "是否退货": np.random.choice(["是", "否"], n, p=[0.08, 0.92]),
    "省份": np.random.choice(["广东", "浙江", "江苏", "北京", "上海", "四川", "湖北", "山东"], n),
}

df = pd.DataFrame(data)

# 计算实付金额（单价 × 销量 × (1 - 折扣率)）
df["实付金额"] = np.round(df["单价"] * df["销量"] * (1 - df["折扣率"]), 2)

# 制造一些缺失值（模拟真实数据）
df.loc[np.random.choice(n, 15, replace=False), "客户评分"] = np.nan
df.loc[np.random.choice(n, 10, replace=False), "折扣率"] = np.nan

# 制造几个异常值
df.loc[0, "单价"] = 9999.99  # 天价单品
df.loc[1, "销量"] = 500       # 异常大单

# 保存
output_path = "demo_sales_data.xlsx"
df.to_excel(output_path, index=False, engine="openpyxl")
print(f"✅ 演示数据已生成: {output_path}")
print(f"   {n} 行 × {len(df.columns)} 列")
print(f"   列: {', '.join(df.columns)}")
print(f"   含缺失值 + 异常值，模拟真实场景")
