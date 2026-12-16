"""后端接口测试（unittest + Flask test client）。

作者：贺欢 2024214353

运行：python -m unittest discover -s tests -v
"""
import unittest

from app import create_app
from app.extensions import db


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("config.TestConfig")
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self._make_user("hehuan", "hehuan123", "贺欢", "manager")
        self._make_user("lisi", "123456", "李思", "member")

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    # ---------------- 辅助方法 ----------------
    def _make_user(self, username, password, display_name, role):
        response = self.client.post(
            "/api/auth/register",
            json={"username": username, "password": password, "display_name": display_name, "role": role},
        )
        self.assertEqual(response.status_code, 201)
        self.client.post("/api/auth/logout")
        return response.get_json()["user"]["id"]

    def login(self, username, password):
        response = self.client.post("/api/auth/login", json={"username": username, "password": password})
        self.assertEqual(response.status_code, 200)

    def create_project(self, name="测试项目"):
        response = self.client.post("/api/projects", json={"name": name, "description": "测试用"})
        self.assertEqual(response.status_code, 201)
        return response.get_json()["project"]["id"]

    def create_task(self, project_id, title="写接口", **extra):
        payload = {"title": title, "priority": "high", **extra}
        response = self.client.post(f"/api/projects/{project_id}/tasks", json=payload)
        self.assertEqual(response.status_code, 201)
        return response.get_json()["task"]["id"]

    # ---------------- 用例 ----------------
    def test_public_pages_do_not_require_login(self):
        self.assertEqual(self.client.get("/api/projects").status_code, 200)
        self.assertEqual(self.client.get("/api/stats/overview").status_code, 200)

    def test_register_login_logout(self):
        response = self.client.post(
            "/api/auth/register",
            json={"username": "wangwu", "password": "123456", "display_name": "王五"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get("/api/auth/me").get_json()["user"]["username"], "wangwu")

        self.client.post("/api/auth/logout")
        self.assertIsNone(self.client.get("/api/auth/me").get_json()["user"])

        response = self.client.post("/api/auth/login", json={"username": "wangwu", "password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_duplicate_username_rejected(self):
        response = self.client.post(
            "/api/auth/register", json={"username": "lisi", "password": "123456"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("已被注册", response.get_json()["error"])

    def test_creating_project_requires_login(self):
        response = self.client.post("/api/projects", json={"name": "未登录项目"})
        self.assertEqual(response.status_code, 401)

    def test_project_and_task_require_name(self):
        self.login("hehuan", "hehuan123")
        response = self.client.post("/api/projects", json={"name": "   "})
        self.assertEqual(response.status_code, 400)
        self.assertIn("不能为空", response.get_json()["error"])

        project_id = self.create_project()
        response = self.client.post(f"/api/projects/{project_id}/tasks", json={"title": ""})
        self.assertEqual(response.status_code, 400)

    def test_task_flow_todo_doing_done(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        task_id = self.create_task(project_id)

        # 待办 → 进行中
        response = self.client.post(f"/api/tasks/{task_id}/advance")
        self.assertEqual(response.get_json()["task"]["status"], "doing")
        # 进行中 → 已完成
        response = self.client.post(f"/api/tasks/{task_id}/advance")
        self.assertEqual(response.get_json()["task"]["status"], "done")
        # 已完成没有下一步
        self.assertEqual(self.client.post(f"/api/tasks/{task_id}/advance").status_code, 400)

    def test_illegal_transition_rejected(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        task_id = self.create_task(project_id)

        # 待办不能直接跳到已完成
        response = self.client.post(f"/api/tasks/{task_id}/status", json={"status": "done"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("不允许", response.get_json()["error"])
        # 取消已完成后可以重新打开
        self.client.post(f"/api/tasks/{task_id}/advance")
        self.client.post(f"/api/tasks/{task_id}/advance")
        response = self.client.post(f"/api/tasks/{task_id}/status", json={"status": "doing"})
        self.assertEqual(response.status_code, 200)

    def test_only_manager_deletes_and_only_done_tasks(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        task_id = self.create_task(project_id)

        # 成员不能删任务
        self.client.post("/api/auth/logout")
        self.login("lisi", "123456")
        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}").status_code, 403)
        # 成员可以流转任务
        self.assertEqual(self.client.post(f"/api/tasks/{task_id}/advance").status_code, 200)

        # 项目经理删除进行中的任务也会被拦下
        self.client.post("/api/auth/logout")
        self.login("hehuan", "hehuan123")
        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}").status_code, 400)

        # 完成后可删除
        self.client.post(f"/api/tasks/{task_id}/advance")
        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}").status_code, 200)

    def test_archived_project_rejects_new_task(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        self.assertEqual(self.client.post(f"/api/projects/{project_id}/archive").status_code, 200)

        response = self.client.post(f"/api/projects/{project_id}/tasks", json={"title": "新任务"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("归档", response.get_json()["error"])

    def test_board_columns_and_stats(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        t1 = self.create_task(project_id, "任务一", priority="low")
        self.create_task(project_id, "任务二", priority="high")
        self.client.post(f"/api/tasks/{t1}/advance")          # 进行中
        self.client.post(f"/api/tasks/{t1}/advance")          # 已完成

        board = self.client.get(f"/api/projects/{project_id}/board").get_json()
        self.assertEqual([c["status"] for c in board["columns"]], ["todo", "doing", "done"])
        self.assertEqual([c["count"] for c in board["columns"]], [1, 0, 1])

        stats = self.client.get("/api/stats/overview").get_json()
        self.assertEqual(stats["projects"], 1)
        self.assertEqual(stats["total_tasks"], 2)
        self.assertEqual(stats["done"], 1)
        self.assertEqual(stats["completion_rate"], 50)

    def test_filter_tasks_by_priority(self):
        self.login("hehuan", "hehuan123")
        project_id = self.create_project()
        self.create_task(project_id, "低优先级任务", priority="low")
        self.create_task(project_id, "高优先级任务", priority="high")

        response = self.client.get(f"/api/projects/{project_id}/tasks?priority=high")
        data = response.get_json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["items"][0]["title"], "高优先级任务")

        # 非法优先级忽略筛选，返回全部
        all_tasks = self.client.get(f"/api/projects/{project_id}/tasks?priority=urgent").get_json()
        self.assertEqual(all_tasks["total"], 2)


if __name__ == "__main__":
    unittest.main()
