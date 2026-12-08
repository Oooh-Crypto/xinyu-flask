# -*- coding: utf-8 -*-
"""配置模块：开发 / 生产环境区分。

说明：
flask_py38 环境里没有安装 python-dotenv，这里用内置的轻量解析器读取 .env，
不额外引入第三方依赖。
"""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _load_env(path=None):
    """读取项目根目录下的 .env（不存在则静默跳过）。"""
    path = path or os.path.join(BASE_DIR, ".env")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


_load_env()


class BaseConfig(object):
    # 安全
    SECRET_KEY = os.environ.get("SECRET_KEY", "xinyu-dev-secret-key-change-me")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # 数据库：默认 MySQL（Navicat / PyMySQL 管理）
    # 本地临时调试可设置 USE_SQLITE=1 走 SQLite
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 3600,
    }

    # CSRF
    WTF_CSRF_TIME_LIMIT = None

    # 业务参数
    DAILY_REMINDER_AT = "21:30"
    CHAT_HOURLY_LIMIT = 20          # AI 陪伴每小时条数上限
    CHAT_MAX_LENGTH = 500
    TREEHOLE_REPORT_HIDE = 3        # 举报三次自动下线
    PAGE_SIZE = 12
    TIMEZONE = os.environ.get("TIMEZONE", "Asia/Shanghai")
    HOTLINE = os.environ.get("HOTLINE", "")   # 心理援助热线，后台配置，不硬编码


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + os.path.join(BASE_DIR, "xinyu_dev.db")
        if os.environ.get("USE_SQLITE") == "1"
        else "mysql+pymysql://root:123456@127.0.0.1:3306/xinyu?charset=utf8mb4"
    )
    SQLALCHEMY_ECHO = False


class TestingConfig(BaseConfig):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CHAT_HOURLY_LIMIT = 3


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "")
    SESSION_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name=None):
    return config_by_name.get(name or os.environ.get("FLASK_ENV", "development"), DevelopmentConfig)
