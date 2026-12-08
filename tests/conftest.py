# -*- coding: utf-8 -*-
"""测试公共装置（不依赖 pytest，用标准库 unittest 即可运行）。"""
from app import create_app
from app.extensions import db
from app.seed import seed_all


def make_app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        seed_all()
    return app


def login(client, account="demo", password="demo1234"):
    return client.post("/auth/login",
                       data={"account": account, "password": password},
                       follow_redirects=True)
