# -*- coding: utf-8 -*-
"""账号与认证测试：注册、登录、错误密码、退出。"""
import unittest

from tests.conftest import make_app


class AuthTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.client = self.app.test_client()

    def test_login_page(self):
        resp = self.client.get("/auth/login")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("登录心屿", resp.get_data(as_text=True))

    def test_login_success(self):
        resp = self.client.post("/auth/login",
                                data={"account": "demo", "password": "demo1234"},
                                follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("林间的风", resp.get_data(as_text=True))

    def test_login_wrong_password(self):
        resp = self.client.post("/auth/login",
                                data={"account": "demo", "password": "wrong"})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("账号或密码不正确", resp.get_data(as_text=True))

    def test_register(self):
        resp = self.client.post("/auth/register", data={
            "username": "newuser", "nickname": "新用户",
            "email": "new@xinyu.local", "password": "123456", "confirm": "123456",
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("情绪打卡", resp.get_data(as_text=True))

    def test_logout(self):
        self.client.post("/auth/login", data={"account": "demo", "password": "demo1234"})
        resp = self.client.get("/auth/logout", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

    def test_protected_redirect(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/auth/login", resp.headers["Location"])


if __name__ == "__main__":
    unittest.main()
