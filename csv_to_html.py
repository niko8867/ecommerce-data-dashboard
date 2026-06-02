import pandas as pd

# 读取 CSV 文件
df = pd.read_csv("orders.csv")

# 将 DataFrame 转换为 HTML 表格，并给表格加上 id="order-table"
html_table = df.to_html(index=False, table_id="order-table", border=1, classes="")

# 完整的 HTML 页面模板
html_page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>订单表格</title>
    <style>
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <h1>模拟电商订单（{len(df)} 条记录）</h1>
    {html_table}
</body>
</html>
"""

# 保存为 test_page.html
with open("test_page.html", "w", encoding="utf-8") as f:
    f.write(html_page)

print(f"✅ 已生成 test_page.html，包含 {len(df)} 行订单数据。")