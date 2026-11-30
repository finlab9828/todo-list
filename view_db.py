import sqlite3
import os

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'todos.db')

def view_todos():
    if not os.path.exists(DATABASE):
        print("尚未找到 todos.db 資料庫檔案。請先啟動 app.py 以初始化資料庫。")
        return

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM todos ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\n[資訊] 目前資料表 todos 內沒有任何資料。\n")
        return

    print("\n" + "=" * 70)
    print(f"{'ID':<4} | {'狀態':<6} | {'建立時間':<19} | {'標題與說明'}")
    print("-" * 70)
    for row in rows:
        status = "已完成" if row['completed'] else "進行中"
        desc = f" ({row['description']})" if row['description'] else ""
        print(f"{row['id']:<4} | {status:<6} | {row['created_at']:<19} | {row['title']}{desc}")
    print("=" * 70 + f"\n共計 {len(rows)} 筆資料。\n")

if __name__ == '__main__':
    view_todos()

