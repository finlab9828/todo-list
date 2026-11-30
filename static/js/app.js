// 應用程式狀態
let todos = [];
let currentFilter = 'all';

// DOM 元素
const todoForm = document.getElementById('todo-form');
const titleInput = document.getElementById('todo-title');
const descInput = document.getElementById('todo-desc');
const todoList = document.getElementById('todo-list');
const emptyState = document.getElementById('empty-state');
const filterButtons = document.querySelectorAll('.filter-btn');
const clearCompletedBtn = document.getElementById('clear-completed-btn');

// 統計元素
const countAll = document.getElementById('count-all');
const countActive = document.getElementById('count-active');
const countCompleted = document.getElementById('count-completed');

// 編輯 Dialog 元素
const editDialog = document.getElementById('edit-dialog');
const editForm = document.getElementById('edit-form');
const editIdInput = document.getElementById('edit-id');
const editTitleInput = document.getElementById('edit-title');
const editDescInput = document.getElementById('edit-desc');
const cancelEditBtn = document.getElementById('cancel-edit-btn');

// XSS 防護輔助函式
function escapeHtml(text) {
  if (!text) return '';
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;'
  };
  return text.replace(/[&<>"']/g, m => map[m]);
}

// 格式化時間 (YYYY/MM/DD HH:mm)
function formatTimestamp(timestampStr) {
  if (!timestampStr) return '';
  try {
    const date = new Date(timestampStr.replace(' ', 'T') + 'Z');
    if (isNaN(date.getTime())) return timestampStr;
    return date.toLocaleString('zh-TW', {
      hour12: false,
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch (e) {
    return timestampStr;
  }
}

// 載入所有代辦事項 (Read)
async function loadTodos() {
  try {
    const res = await fetch('/api/todos');
    if (!res.ok) throw new Error('讀取資料失敗');
    todos = await res.json();
    render();
  } catch (err) {
    console.error(err);
    alert('無法載入待辦清單，請確認伺服器運作正常。');
  }
}

// 新增代辦事項 (Create)
todoForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const title = titleInput.value.trim();
  const description = descInput.value.trim();

  if (!title) return;

  try {
    const res = await fetch('/api/todos', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description })
    });

    if (!res.ok) {
      const data = await res.json();
      throw new Error(data.error || '新增失敗');
    }

    const newTodo = await res.json();
    todos.unshift(newTodo);
    titleInput.value = '';
    descInput.value = '';
    titleInput.focus();
    render();
  } catch (err) {
    alert(err.message);
  }
});

// 切換完成狀態 (Toggle Update)
async function toggleTodo(id) {
  try {
    const res = await fetch(`/api/todos/${id}/toggle`, {
      method: 'PATCH'
    });

    if (!res.ok) throw new Error('切換狀態失敗');

    const updated = await res.json();
    const index = todos.findIndex(t => t.id === id);
    if (index !== -1) {
      todos[index] = updated;
      render();
    }
  } catch (err) {
    alert(err.message);
  }
}

// 開啟編輯視窗
function openEditModal(id) {
  const item = todos.find(t => t.id === id);
  if (!item) return;

  editIdInput.value = item.id;
  editTitleInput.value = item.title;
  editDescInput.value = item.description || '';
  editDialog.showModal();
}

// 取消編輯
cancelEditBtn.addEventListener('click', () => {
  editDialog.close();
});

// 儲存編輯修改 (Update)
editForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const id = parseInt(editIdInput.value, 10);
  const title = editTitleInput.value.trim();
  const description = editDescInput.value.trim();

  if (!title) return;

  try {
    const res = await fetch(`/api/todos/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description })
    });

    if (!res.ok) {
      const data = await res.json();
      throw new Error(data.error || '更新失敗');
    }

    const updated = await res.json();
    const index = todos.findIndex(t => t.id === id);
    if (index !== -1) {
      todos[index] = updated;
      render();
    }
    editDialog.close();
  } catch (err) {
    alert(err.message);
  }
});

// 刪除代辦事項 (Delete)
async function deleteTodo(id) {
  if (!confirm('確定要刪除這筆待辦事項嗎？')) return;

  try {
    const res = await fetch(`/api/todos/${id}`, {
      method: 'DELETE'
    });

    if (!res.ok) throw new Error('刪除失敗');

    todos = todos.filter(t => t.id !== id);
    render();
  } catch (err) {
    alert(err.message);
  }
}

// 清除所有已完成項目
clearCompletedBtn.addEventListener('click', async () => {
  const completedCount = todos.filter(t => t.completed === 1).length;
  if (completedCount === 0) {
    alert('目前沒有已完成的項目');
    return;
  }

  if (!confirm(`確定要清除所有已完成的 ${completedCount} 個項目嗎？`)) return;

  try {
    const res = await fetch('/api/todos/clear-completed', {
      method: 'DELETE'
    });

    if (!res.ok) throw new Error('清除失敗');

    todos = todos.filter(t => t.completed !== 1);
    render();
  } catch (err) {
    alert(err.message);
  }
});

// 篩選按鈕事件
filterButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    filterButtons.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentFilter = btn.dataset.filter;
    render();
  });
});

// 渲染畫面
function render() {
  // 1. 更新統計數字
  const total = todos.length;
  const completed = todos.filter(t => t.completed === 1).length;
  const active = total - completed;

  countAll.textContent = total;
  countActive.textContent = active;
  countCompleted.textContent = completed;

  // 2. 根據目前篩選條件過濾
  let filtered = todos;
  if (currentFilter === 'active') {
    filtered = todos.filter(t => t.completed === 0);
  } else if (currentFilter === 'completed') {
    filtered = todos.filter(t => t.completed === 1);
  }

  // 3. 空狀態處理
  if (filtered.length === 0) {
    emptyState.style.display = 'block';
    todoList.innerHTML = '';
    return;
  } else {
    emptyState.style.display = 'none';
  }

  // 4. 產生清單 HTML
  todoList.innerHTML = filtered.map(item => `
    <li class="todo-item ${item.completed ? 'completed' : ''}" data-id="${item.id}">
      <label class="checkbox-container" title="${item.completed ? '標記為未完成' : '標記為完成'}">
        <input 
          type="checkbox" 
          ${item.completed ? 'checked' : ''} 
          onchange="toggleTodo(${item.id})"
        />
      </label>
      <div class="todo-content">
        <div class="todo-item-title">${escapeHtml(item.title)}</div>
        ${item.description ? `<div class="todo-item-desc">${escapeHtml(item.description)}</div>` : ''}
        <div class="todo-item-meta">${formatTimestamp(item.created_at)}</div>
      </div>
      <div class="todo-actions">
        <button class="btn-icon edit-btn" onclick="openEditModal(${item.id})" title="編輯">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
            <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
          </svg>
        </button>
        <button class="btn-icon delete-btn" onclick="deleteTodo(${item.id})" title="刪除">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="3 6 5 6 21 6"></polyline>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
          </svg>
        </button>
      </div>
    </li>
  `).join('');
}

// 頁面初次載入
document.addEventListener('DOMContentLoaded', loadTodos);

