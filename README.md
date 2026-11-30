# 極簡待辦清單 (Flask + SQLite TODO List)

這是一個使用 **Python Flask** 與 **SQLite** 資料庫打造的簡潔待辦清單（TODO List）應用程式，提供直覺且完整的 CRUD（增查改刪）前端互動介面。

---

## ✨ 功能特色

- **Create（新增）**：快速建立待辦事項，支援標題與備註補充說明。
- **Read（讀取 / 檢視）**：
  - 即時顯示所有待辦項目與建立時間。
  - 支援分類篩選（「全部」、「進行中」、「已完成」）。
  - 狀態即時統計徽章（Badge Counters）。
- **Update（更新）**：
  - 一鍵勾選切換完成狀態（支援劃線樣式）。
  - 點擊編輯按鈕開啟視窗，彈性修改標題與備註內容。
- **Delete（刪除）**：
  - 單筆快速刪除功能（具確認提示）。
  - 一鍵清除所有已完成項目。
- **架構簡約輕量**：採用原生 Fetch API 與純 CSS，無外部肥大框架依賴，啟動速度極快。

---

## 📁 專案目錄結構

```text
todo-list/
├── app.py              # Flask 主程式與 CRUD RESTful API 路由
├── requirements.txt    # 依賴套件清單 (Flask)
├── templates/
│   └── index.html      # 前端主要視圖模板
├── static/
│   ├── css/
│   │   └── style.css   # 介面樣式表
│   └── js/
│       └── app.js      # 前端非同步互動邏輯 (Fetch API)
└── README.md           # 專案說明文件
```

---

## 🚀 快速開始

### 1. 安裝環境依賴

確認已安裝 Python 3.8+ 後，在專案目錄下執行：

```powershell
pip install -r requirements.txt
```

### 2. 啟動應用程式

```powershell
python app.py
```

初次啟動時，程式會自動建立 `todos.db` SQLite 資料庫檔案及資料表。

### 3. 開啟瀏覽器訪問

開啟瀏覽器前往：[http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 📡 RESTful API 規格

| 方法 | 端點 | 說明 | 範例 Payload |
|---|---|---|---|
| `GET` | `/api/todos` | 取得所有待辦事項 | - |
| `POST` | `/api/todos` | 建立新待辦事項 | `{"title": "買牛奶", "description": "全脂鮮乳 1 瓶"}` |
| `PUT` | `/api/todos/<id>` | 更新待辦事項內容 | `{"title": "新標題", "description": "新備註"}` |
| `PATCH` | `/api/todos/<id>/toggle` | 切換待辦事項完成狀態 | - |
| `DELETE` | `/api/todos/<id>` | 刪除指定待辦事項 | - |
| `DELETE` | `/api/todos/clear-completed` | 清除所有已完成項目 | -


