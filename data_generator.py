import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

# 设置随机种子，保证每次生成的数据一样
np.random.seed(42)
random.seed(42)


def generate_data():
    print("开始生成模拟数据...")

    # 1. 基础配置
    categories = ["数码电器", "服饰鞋包", "食品生鲜", "家居日用", "美妆个护"]
    channels = ["APP", "小程序", "PC官网", "线下门店"]
    regions = ["华东", "华北", "华南", "华中", "西南", "西北", "东北"]

    # 不同类别的价格区间和利润率
    price_range = {"数码电器": (800, 5000), "服饰鞋包": (100, 900), "食品生鲜": (20, 200),
                   "家居日用": (50, 600), "美妆个护": (80, 800)}
    margin = {"数码电器": 0.12, "服饰鞋包": 0.35, "食品生鲜": 0.18, "家居日用": 0.28, "美妆个护": 0.40}

    records = []
    today = datetime.now()

    # 生成 2500 条数据
    for i in range(1, 2501):
        cat = random.choices(categories, weights=[0.28, 0.22, 0.20, 0.18, 0.12])[0]
        chan = random.choices(channels, weights=[0.42, 0.28, 0.18, 0.12])[0]
        reg = random.choices(regions, weights=[0.24, 0.20, 0.18, 0.14, 0.12, 0.07, 0.05])[0]

        # 随机日期（过去180天内）
        days_ago = random.randint(0, 179)
        order_date = (today - timedelta(days=days_ago)).strftime("%Y-%m-%d")

        # 价格、销量、销售额
        lo, hi = price_range[cat]
        price = round(random.uniform(lo, hi), 2)
        qty = random.randint(1, 7)
        amount = round(price * qty, 2)

        # 利润和评分
        profit = round(amount * margin[cat], 2)
        score = round(min(5.0, max(1.0, np.random.normal(4.2, 0.5))), 1)

        records.append({
            "订单编号": f"SO2024{i:06d}",
            "订单日期": order_date,
            "商品类别": cat,
            "销售渠道": chan,
            "地区": reg,
            "单价": price,
            "销量": qty,
            "销售额": amount,
            "利润": profit,
            "客户评分": score
        })

    df = pd.DataFrame(records)

    # 2. 故意注入“脏数据”（为了演示实验要求的预处理过程）
    print("注入异常数据用于清洗测试...")
    dirty_data = [
        {"订单编号": "SO2024DIRTY1", "订单日期": today.strftime("%Y-%m-%d"), "商品类别": "食品生鲜", "销售渠道": "APP",
         "地区": "华东", "单价": 50.0, "销量": 2, "销售额": np.nan, "利润": 10.0, "客户评分": 4.0},  # 缺失值
        {"订单编号": "SO2024DIRTY2", "订单日期": today.strftime("%Y-%m-%d"), "商品类别": "服饰鞋包",
         "销售渠道": "小程序", "地区": "华北", "单价": 200.0, "销量": -1, "销售额": -200.0, "利润": -50.0,
         "客户评分": 3.0},  # 负销量/负销售额
        {"订单编号": "SO2024DIRTY3", "订单日期": today.strftime("%Y-%m-%d"), "商品类别": "数码电器",
         "销售渠道": "PC官网", "地区": "华南", "单价": 1000.0, "销量": 1, "销售额": 999999.0, "利润": 10000.0,
         "客户评分": 5.0}  # 异常极值
    ]
    df = pd.concat([df, pd.DataFrame(dirty_data)], ignore_index=True)

    # 3. 数据预处理
    print(f"清洗前数据量: {len(df)}")

    # 剔除空值
    df = df.dropna()
    # 剔除销量<=0 或 销售额<=0 的数据
    df = df[(df["销量"] > 0) & (df["销售额"] > 0)]

    # 使用 3σ 原则剔除销售额异常极值
    mean_amt = df["销售额"].mean()
    std_amt = df["销售额"].std()
    df = df[(df["销售额"] >= mean_amt - 3 * std_amt) & (df["销售额"] <= mean_amt + 3 * std_amt)]

    print(f"清洗后数据量: {len(df)}")

    # 转换日期格式
    df["订单日期"] = pd.to_datetime(df["订单日期"])

    # 4. 保存为 CSV 文件
    # 检查 data 文件夹是否存在
    if not os.path.exists("data"):
        os.makedirs("data")

    file_path = "data/sales_data.csv"
    df.to_csv(file_path, index=False, encoding="utf-8-sig")
    print(f"数据已成功保存至 {file_path}")


if __name__ == "__main__":
    generate_data()