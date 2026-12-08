# -*- coding: utf-8 -*-
"""日记测试：创建、软删除、回收站。"""
import unittest

from app.models.diary import Diary
from tests.conftest import make_app, login


class DiaryTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.client = app_client = self.app.test_client()
        login(app_client)

    def test_create(self):
        resp = self.client.post("/diary/create", data={
            "title": "单元测试", "content": "写下一点内容", "tags": ["日常", "学业"],
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        with self.app.app_context():
            row = Diary.query.filter_by(title="单元测试").first()
            self.assertIsNotNone(row)
            self.assertIn("日常", row.tags)

    def test_soft_delete_and_restore(self):
        with self.app.app_context():
            row = Diary.query.order_by(Diary.id.desc()).first()
            diary_id = row.id
        self.client.post("/diary/{}/delete".format(diary_id), follow_redirects=True)
        with self.app.app_context():
            row = Diary.query.get(diary_id)
            self.assertIsNotNone(row.deleted_at)
        resp = self.client.get("/diary/trash")
        self.assertEqual(resp.status_code, 200)
        self.client.post("/diary/{}/restore".format(diary_id), follow_redirects=True)
        with self.app.app_context():
            self.assertIsNone(Diary.query.get(diary_id).deleted_at)


if __name__ == "__main__":
    unittest.main()
