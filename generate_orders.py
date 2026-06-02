import pandas as pd
import random
from datetime import date, timedelta

random.seed(42)

products = [
    ("无线蓝牙耳机", "电子产品"),
    ("手机充电器", "电子产品"),
    ("机械键盘", "电子产品"),
    ("瑜伽垫", "运动户外"),
    ("运动水壶", "运动户外"),
    ("跑鞋", "运动户外"),
    ("小说《三体》", "图书"),
    ("Python编程入门", "图书"),
    ("有机燕麦片", "食品"),
    ("混合坚果", "食品"),
    ("保温杯", "家居用品"),
    ("台灯", "家居用品")
]

def generate_row(i):
    order_id = f"ORD-{i:04d}"
    product_name, category = random.choice(products)
    quantity = random.randint(1, 10)
    unit_price = round(random.uniform(10.0, 500.0), 2)

    start_date = date(2024, 1, 1)
    end_date = date(2024, 6, 30)
    delta_days = (end_date - start_date).days
    random_days = random.randint(0, delta_days)
    order_date = start_date + timedelta(days=random_days)
    
    # 直接返回字符串
    order_date_str = order_date.strftime('%Y-%m-%d')
    return (order_id, product_name, category, quantity, unit_price, order_date_str)

data = [generate_row(i) for i in range(1, 201)]

columns = ["order_id", "product_name", "category", "quantity", "unit_price", "order_date"]
df = pd.DataFrame(data, columns=columns)

# 保存，确保不写索引
df.to_csv("orders.csv", index=False, encoding="utf-8-sig")

print("✅ 新 CSV 已生成，请打开 orders.csv 检查日期列")
# 额外显示前 3 行确认
print(df.head(3))