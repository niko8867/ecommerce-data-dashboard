import pymysql
import random
from datetime import date, timedelta

# 连接数据库
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='123456',   # 替换成真实密码
    database='e_commerce',
    charset='utf8mb4'
)
cursor = conn.cursor()

# 先清空表，避免主键冲突
cursor.execute("TRUNCATE TABLE orders")

# 产品池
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

random.seed(42)
sql = "INSERT INTO orders (order_id, product_name, category, quantity, unit_price, order_date) VALUES (%s, %s, %s, %s, %s, %s)"

for i in range(1, 201):
    order_id = f"ORD-{i:04d}"
    product_name, category = random.choice(products)
    quantity = random.randint(1, 10)
    unit_price = round(random.uniform(10.0, 500.0), 2)
    
    start_date = date(2024, 1, 1)
    end_date = date(2024, 6, 30)
    delta_days = (end_date - start_date).days
    order_date = start_date + timedelta(days=random.randint(0, delta_days))
    # 直接把 date 对象传给 MySQL，不经过字符串转换，避免任何格式歧义
    cursor.execute(sql, (order_id, product_name, category, quantity, unit_price, order_date))

conn.commit()
print("✅ 200 行数据已成功写入 MySQL！")
cursor.close()
conn.close()