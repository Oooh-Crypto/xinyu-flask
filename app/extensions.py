# -*- coding: utf-8 -*-
"""扩展对象集中初始化，避免循环引用。

flask_py38 环境中可用：Flask-SQLAlchemy、Flask-WTF、Flask-Cors。
（没有 Flask-Login / Flask-Migrate / Flask-Caching，登录态与建表分别由
 session + 自建装饰器、SQL 脚本 / db.create_all 承担。）
"""
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_cors import CORS

db = SQLAlchemy()
csrf = CSRFProtect()
cors = CORS()
