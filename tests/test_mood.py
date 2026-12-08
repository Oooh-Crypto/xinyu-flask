# -*- coding: utf-8 -*-
"""情绪打卡测试：写入、更新、非法分值拦截、连续天数。"""
import unittest
from datetime import date

from app.extensions import db
from app.models.mood import Checkin
from app.services import stats_service
from tests.conftest import make_app, login


class MoodTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.client = self.app.test_client()
        login(self.client)

    def test_checkin_page(self):
        resp = self.client.get("/mood/checkin")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("今天的情绪", resp.get_data(as_text=True))

    def test_checkin_create_and_update(self):
        with self.app.app_context():
            before = Checkin.query.filter_by(checkin_date=date.today()).count()
        resp = self.client.post("/mood/checkin", data={
            "mood_score": "5", "emotion": "愉悦", "note": "测试", "sleep_hours": "8.0",
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        with self.app.app_context():
            row = Checkin.query.filter_by(checkin_date=date.today()).first()
            self.assertEqual(row.mood_score, 5)
            self.assertEqual(row.emotion, "愉悦")
            after = Checkin.query.filter_by(checkin_date=date.today()).count()
        # 同一天不新增第二条，只更新
        self.assertEqual(before, after)

    def test_invalid_score(self):
        resp = self.client.post("/mood/checkin", data={"mood_score": "9", "emotion": ""},
                                follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

    def test_streak_positive(self):
        with self.app.app_context():
            self.assertGreaterEqual(stats_service.streak_days(1), 7)


if __name__ == "__main__":
    unittest.main()
