import sqlite3
import pandas as pd
from pathlib import Path
from playwright.sync_api import sync_playwright

def extract_table_to_dataframe():
    """用 Playwright 打开本地 HTML，抓取 id="order-table" 的表格"""
    # 构建本地 HTML 的 file:// 路径
    html_path = Path(__file__).parent / "test_page.html"
    file_url = html_path.as_uri()
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(file_url)
        
        # 等待表格加载（确保 DOM 中存在）
        page.wait_for_selector("#order-table")
        
        # 用 JavaScript 一次性提取所有行（表头 + 数据）
        data = page.evaluate("""
            () => {
                const table = document.getElementById('order-table');
                if (!table) return [];
                const rows = table.querySelectorAll('tr');
                const result = [];
                rows.forEach(row => {
                    const cells = row.querySelectorAll('th, td');
                    const rowData = [];
                    cells.forEach(cell => rowData.push(cell.innerText.trim()));
                    result.push(rowData);
                });
                return result;
            }
        """)
        
        browser.close()
    
    if not data or len(data) < 2:
        raise ValueError("表格没有数据，请检查 HTML 文件中是否有 id='order-table' 的表格")
    
    # 第一行是表头
    columns = data[0]
    rows = data[1:]
    
    df = pd.DataFrame(rows, columns=columns)
    return df

def save_to_sqlite(df, db_name="orders.db", table_name="orders"):
    """将 DataFrame 保存到 SQLite 数据库"""
    conn = sqlite3.connect(db_name)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
    print(f"✅ 成功写入 {len(df)} 条记录到 {db_name} 的 {table_name} 表。")

if __name__ == "__main__":
    df = extract_table_to_dataframe()
    print("提取的表格预览：")
    print(df.head())
    
    save_to_sqlite(df)