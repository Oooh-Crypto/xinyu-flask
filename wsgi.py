# -*- coding: utf-8 -*-
"""云端 WSGI 入口：gunicorn wsgi:app

- 优先使用环境变量 DATABASE_URL（云 MySQL/PostgreSQL 由平台提供）；
- 未配置数据库时退回临时 SQLite，自动建表并写入演示数据，保证开箱即用；
  免费实例重启后临时库会重置，仅用于课程演示。
"""
import os

os.environ.setdefault("FLASK_ENV", "production")
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/xinyu_cloud.db")

from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app("production")

with app.app_context():
    db.create_all()
    if User.query.count() == 0:
        from app.seed import seed_all
        seed_all()

application = app
