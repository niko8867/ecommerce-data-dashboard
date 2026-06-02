import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import requests
import json
from datetime import date

# ===================== 页面配置 =====================
st.set_page_config(page_title="电商数据看板", layout="wide")

# ===================== 数据库连接 =====================
DB_PATH = "ecommerce.db"   # 如果你的数据库文件叫 orders.db，改成 "orders.db"

@st.cache_data
def load_data():
    """从 SQLite 加载 orders 表全部数据，并缓存"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM orders", conn)
    conn.close()
    # 确保数值列是数字类型
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce')
    # 确保日期类型正确
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    return df

df = load_data()

# ===================== 侧边栏：筛选条件 =====================
st.sidebar.header("🔍 筛选条件")

# 类别下拉框（多选）
categories = df['category'].unique().tolist()
selected_categories = st.sidebar.multiselect(
    "商品类别",
    options=categories,
    default=categories  # 默认全选
)

# 日期范围选择器
min_date = df['order_date'].min().date()
max_date = df['order_date'].max().date()
date_range = st.sidebar.date_input(
    "日期范围",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ===================== 根据条件过滤数据 =====================
if len(date_range) == 2:
    start_date, end_date = date_range
    mask_date = (df['order_date'].dt.date >= start_date) & (df['order_date'].dt.date <= end_date)
else:
    mask_date = pd.Series(True, index=df.index)

if selected_categories:
    mask_cat = df['category'].isin(selected_categories)
else:
    mask_cat = pd.Series(True, index=df.index)

filtered_df = df[mask_date & mask_cat]

# ===================== 主区域：三个指标卡片 =====================
st.title("📊 电商订单数据看板")

# 计算指标
total_sales = (filtered_df['quantity'] * filtered_df['unit_price']).sum()
total_orders = filtered_df.shape[0]
avg_order_value = total_sales / total_orders if total_orders > 0 else 0

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("💰 总销售额", f"¥{total_sales:,.2f}")

with col2:
    st.metric("📦 总订单数", total_orders)

with col3:
    st.metric("🧾 平均客单价", f"¥{avg_order_value:,.2f}")

st.markdown("---")

# ===================== 折线图：按月销售额趋势 =====================
st.subheader("📈 按月销售额趋势")

filtered_df_monthly = filtered_df.copy()
filtered_df_monthly['month'] = filtered_df_monthly['order_date'].dt.to_period('M').astype(str)
monthly_sales = filtered_df_monthly.groupby('month').apply(
    lambda x: (x['quantity'] * x['unit_price']).sum()
).reset_index(name='sales')

fig_line = px.line(
    monthly_sales, x='month', y='sales',
    markers=True, labels={'month': '月份', 'sales': '销售额 (元)'}
)
fig_line.update_traces(line=dict(color='#1f77b4'))
st.plotly_chart(fig_line, use_container_width=True)

# ===================== 柱状图：按商品类别统计销售额 =====================
st.subheader("📊 按商品类别销售额")

category_sales = filtered_df.groupby('category').apply(
    lambda x: (x['quantity'] * x['unit_price']).sum()
).reset_index(name='sales').sort_values('sales', ascending=False)

fig_bar = px.bar(
    category_sales, x='category', y='sales',
    color='category', text_auto=True,
    labels={'category': '商品类别', 'sales': '销售额 (元)'}
)
st.plotly_chart(fig_bar, use_container_width=True)

# ===================== 表格：显示筛选后的原始数据 =====================
st.subheader("📋 筛选后原始数据")
st.dataframe(filtered_df, use_container_width=True)

# ===================== 页脚信息 =====================
st.markdown("---")
st.caption(f"当前显示 {filtered_df.shape[0]} 条记录 | 数据库: {DB_PATH}")

# ===================== 侧边栏底部：发送到飞书 =====================
st.sidebar.markdown("---")
st.sidebar.subheader("📤 发送到飞书")

# Webhook URL 输入框（首次使用需要填写）
webhook_url = st.sidebar.text_input(
    "飞书 Webhook URL",
    type="password",   # 密码输入框，保护隐私
    placeholder="https://open.feishu.cn/open-apis/bot/v2/hook/xxxx",
    help="飞书群聊 → 设置 → 群机器人 → 添加自定义机器人 → 复制 Webhook 地址"
)

# 日期范围文本
if len(date_range) == 2:
    date_str = f"{start_date} ~ {end_date}"
else:
    date_str = "全部"

# 类别文本
if len(selected_categories) == len(categories):
    category_str = "全部"
else:
    category_str = "、".join(selected_categories)

# 按钮
if st.sidebar.button("🚀 发送到飞书", use_container_width=True):
    if not webhook_url:
        st.sidebar.error("请先填写飞书 Webhook URL")
    else:
        # 构造消息文本
        message_text = f"""📊 **电商数据看板 - 数据摘要**

**筛选条件：**
- 日期范围：{date_str}
- 商品类别：{category_str}

**核心指标：**
- 总销售额：¥{total_sales:,.2f}
- 总订单数：{total_orders}
- 平均客单价：¥{avg_order_value:,.2f}

数据更新时间：{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        # 飞书消息体
        payload = {
            "msg_type": "text",
            "content": {
                "text": message_text
            }
        }

        try:
            response = requests.post(
                webhook_url,
                json=payload,
                timeout=10
            )
            result = response.json()

            # 飞书返回格式：{"code": 0, "msg": "success"} 表示成功
            if result.get("code") == 0:
                st.sidebar.success("✅ 消息已成功发送到飞书！")
            else:
                st.sidebar.error(f"发送失败：{result.get('msg', '未知错误')}")

        except requests.exceptions.Timeout:
            st.sidebar.error("请求超时，请检查网络或 Webhook URL 是否正确")
        except Exception as e:
            st.sidebar.error(f"发送出错：{str(e)}")