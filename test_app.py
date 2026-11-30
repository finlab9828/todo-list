import unittest
import json
import os
from app import app, init_db, DATABASE

class TodoAppTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        init_db()

    def test_crud_flow(self):
        # 1. 檢視首頁
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)

        # 2. 建立待辦事項 (Create)
        create_res = self.client.post('/api/todos', json={
            'title': '測試任務一',
            'description': '這是測試說明'
        })
        self.assertEqual(create_res.status_code, 201)
        data = create_res.get_json()
        self.assertEqual(data['title'], '測試任務一')
        self.assertEqual(data['completed'], 0)
        todo_id = data['id']

        # 3. 讀取待辦事項 (Read)
        list_res = self.client.get('/api/todos')
        self.assertEqual(list_res.status_code, 200)
        items = list_res.get_json()
        self.assertTrue(any(item['id'] == todo_id for item in items))

        # 4. 更新待辦事項 (Update - PUT)
        update_res = self.client.put(f'/api/todos/{todo_id}', json={
            'title': '更新後的任務一',
            'description': '更新後的說明'
        })
        self.assertEqual(update_res.status_code, 200)
        updated_data = update_res.get_json()
        self.assertEqual(updated_data['title'], '更新後的任務一')
        self.assertEqual(updated_data['description'], '更新後的說明')

        # 5. 切換完成狀態 (Update - PATCH toggle)
        toggle_res = self.client.patch(f'/api/todos/{todo_id}/toggle')
        self.assertEqual(toggle_res.status_code, 200)
        toggled_data = toggle_res.get_json()
        self.assertEqual(toggled_data['completed'], 1)

        # 6. 刪除待辦事項 (Delete)
        delete_res = self.client.delete(f'/api/todos/{todo_id}')
        self.assertEqual(delete_res.status_code, 200)

        # 7. 確認刪除
        check_res = self.client.get(f'/api/todos/{todo_id}')
        # 404 or list not contains
        list_res2 = self.client.get('/api/todos')
        items2 = list_res2.get_json()
        self.assertFalse(any(item['id'] == todo_id for item in items2))

if __name__ == '__main__':
    unittest.main()

