# -*- coding: utf-8 -*-
"""测评计分与报告测试。"""
import unittest

from app.models.assessment import ScaleRecord
from app.services import assess_service
from tests.conftest import make_app, login


class AssessTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.client = self.app.test_client()
        login(self.client)

    def test_levels(self):
        self.assertEqual(assess_service.level_of("PHQ-9", 3, 27), "none")
        self.assertEqual(assess_service.level_of("PHQ-9", 8, 27), "mild")
        self.assertEqual(assess_service.level_of("PHQ-9", 12, 27), "moderate")
        self.assertEqual(assess_service.level_of("PHQ-9", 18, 27), "moderately_severe")
        self.assertEqual(assess_service.level_of("PHQ-9", 22, 27), "severe")

    def test_compute(self):
        with self.app.app_context():
            from app.models.assessment import Scale
            scale = Scale.query.filter_by(code="PHQ-9").first()
            result = assess_service.compute_record(scale, [1] * 9)
            self.assertEqual(result["total"], 9)
            self.assertEqual(result["level"], "mild")
            self.assertEqual(len(result["dims"]), 4)

    def test_quiz_submit_creates_record(self):
        data = {"a{}".format(i): "2" for i in range(9)}
        resp = self.client.post("/assessment/PHQ-9/quiz", data=data)
        self.assertEqual(resp.status_code, 302)
        with self.app.app_context():
            record = ScaleRecord.query.order_by(ScaleRecord.id.desc()).first()
            self.assertEqual(record.total_score, 18)
            self.assertEqual(record.level, "moderately_severe")
        follow = self.client.get(resp.headers["Location"])
        self.assertEqual(follow.status_code, 200)
        self.assertIn("你的情绪画像", follow.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
