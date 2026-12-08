# -*- coding: utf-8 -*-
"""建表 + 写入演示数据：python init_db.py"""
from app import create_app
from app.extensions import db
from app.seed import seed_all

app = create_app()

with app.app_context():
    from app import models  # noqa: F401
    db.create_all()
    created = seed_all()
    print("数据库：", app.config["SQLALCHEMY_DATABASE_URI"])
    print("建表完成；演示数据：", "已写入" if created else "已存在，跳过")
    print("演示账号 demo / demo1234；管理员 admin / admin1234")
