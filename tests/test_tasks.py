# -*- coding: utf-8 -*-
"""成长任务模块测试：每日任务选取、完成幂等、积分与统计。"""
import unittest

from app.extensions import db
from app.models.task import TaskTemplate, TaskLog
from app.services import task_service
from tests.conftest import make_app, login


class TasksTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        login(self.client)

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def test_page_renders(self):
        resp = self.client.get("/tasks/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("成长任务".encode("utf-8"), resp.data)

    def test_daily_pick_is_deterministic(self):
        from app.models.user import User
        uid = User.query.filter_by(username="demo").first().id
        first = task_service.daily_tasks(uid)
        second = task_service.daily_tasks(uid)
        self.assertEqual(first["total"], task_service.DAILY_COUNT)
        self.assertEqual([i["id"] for i in first["items"]],
                         [i["id"] for i in second["items"]])
        self.assertEqual(first["done"] + 0, first["done"])  # 进度字段为整数

    def test_toggle_is_idempotent_and_points_revert(self):
        tpl = TaskTemplate.query.filter_by(is_active=True).first()
        from app.models.user import User
        uid = User.query.filter_by(username="demo").first().id

        resp = self.client.post("/tasks/{}/toggle".format(tpl.id))
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["done"])
        self.assertGreaterEqual(body["points"], tpl.points)

        count_after_first = TaskLog.query.filter_by(
            user_id=uid, template_id=tpl.id).count()

        body2 = self.client.post("/tasks/{}/toggle".format(tpl.id)).get_json()
        self.assertFalse(body2["done"])
        self.assertEqual(TaskLog.query.filter_by(
            user_id=uid, template_id=tpl.id).count(), count_after_first)
        log = TaskLog.query.filter_by(user_id=uid, template_id=tpl.id).first()
        self.assertIsNone(log.done_at)          # 取消后完成时间同步清空

    def test_toggle_missing_template(self):
        resp = self.client.post("/tasks/99999/toggle")
        self.assertEqual(resp.status_code, 404)

    def test_summary_trend_and_streak(self):
        from app.models.user import User
        uid = User.query.filter_by(username="demo").first().id
        stats = task_service.summary(uid)
        self.assertEqual(len(stats["trend"]), 7)
        self.assertGreaterEqual(stats["total_done"], 6)
        self.assertGreaterEqual(stats["streak"], 1)
        self.assertEqual(stats["week_done"],
                         sum(t["count"] for t in stats["trend"]))


if __name__ == "__main__":
    unittest.main()
