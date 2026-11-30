import sqlite3
import os
from flask import Flask, render_template, request, jsonify, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'todos.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'simple-todo-secret-key'

def get_db():
    """取得資料庫連線，每個 request 共享同一個連線"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row  # 允許使用字典方式存取欄位
    return db

@app.teardown_appcontext
def close_connection(exception):
    """Request 結束時關閉資料庫連線"""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """初始化資料庫表格"""
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

# 確保資料表已建立
with app.app_context():
    init_db()

# --- 前端頁面路由 ---
@app.route('/')
def index():
    return render_template('index.html')

# --- API 路由 (CRUD) ---

# [Read] 取得所有代辦事項
@app.route('/api/todos', methods=['GET'])
def get_todos():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM todos ORDER BY completed ASC, id DESC')
    rows = cursor.fetchall()
    todos = [dict(row) for row in rows]
    return jsonify(todos)

# [Create] 新增代辦事項
@app.route('/api/todos', methods=['POST'])
def create_todo():
    data = request.get_json() or {}
    title = (data.get('title') or '').strip()
    description = (data.get('description') or '').strip()

    if not title:
        return jsonify({'error': '標題不能為空'}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'INSERT INTO todos (title, description, completed) VALUES (?, ?, 0)',
        (title, description)
    )
    db.commit()
    new_id = cursor.lastrowid

    cursor.execute('SELECT * FROM todos WHERE id = ?', (new_id,))
    new_todo = dict(cursor.fetchone())
    return jsonify(new_todo), 201

# [Update] 修改代辦事項
@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json() or {}
    title = data.get('title')
    description = data.get('description')
    completed = data.get('completed')

    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
    existing = cursor.fetchone()
    if not existing:
        return jsonify({'error': '找不到該代辦事項'}), 404

    # 保留原值若未提供
    new_title = title.strip() if title is not None else existing['title']
    if not new_title:
        return jsonify({'error': '標題不能為空'}), 400

    new_description = description.strip() if description is not None else existing['description']
    new_completed = int(bool(completed)) if completed is not None else existing['completed']

    cursor.execute(
        'UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?',
        (new_title, new_description, new_completed, todo_id)
    )
    db.commit()

    cursor.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
    updated_todo = dict(cursor.fetchone())
    return jsonify(updated_todo)

# [Update] 切換完成狀態 (Toggle)
@app.route('/api/todos/<int:todo_id>/toggle', methods=['PATCH'])
def toggle_todo(todo_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
    existing = cursor.fetchone()
    if not existing:
        return jsonify({'error': '找不到該代辦事項'}), 404

    new_status = 0 if existing['completed'] else 1
    cursor.execute('UPDATE todos SET completed = ? WHERE id = ?', (new_status, todo_id))
    db.commit()

    cursor.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
    updated_todo = dict(cursor.fetchone())
    return jsonify(updated_todo)

# [Delete] 刪除單筆代辦事項
@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
    if not cursor.fetchone():
        return jsonify({'error': '找不到該代辦事項'}), 404

    cursor.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    db.commit()
    return jsonify({'message': '刪除成功', 'id': todo_id})

# [Delete] 清除所有已完成項目
@app.route('/api/todos/clear-completed', methods=['DELETE'])
def clear_completed():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM todos WHERE completed = 1')
    db.commit()
    return jsonify({'message': '已清除所有已完成項目'})

if __name__ == '__main__':
    init_db()
    print("TODO List 應用程式啟動中: http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
