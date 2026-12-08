# -*- coding: utf-8 -*-
"""应用工厂：注册扩展、蓝图、错误页、模板全局变量与 CLI 命令。"""
import os
from datetime import date

from flask import Flask, render_template, redirect, url_for

from config import get_config
from .extensions import db, csrf, cors
from .utils.helpers import human_date


def create_app(config_name=None):
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    # 扩展
    db.init_app(app)
    csrf.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # 蓝图（按功能模块拆分）
    from .views.auth import bp as auth_bp
    from .views.main import bp as main_bp
    from .views.mood import bp as mood_bp
    from .views.diary import bp as diary_bp
    from .views.assessment import bp as assessment_bp
    from .views.healing import bp as healing_bp
    from .views.companion import bp as companion_bp
    from .views.community import bp as community_bp
    from .views.stats import bp as stats_bp
    from .views.admin import bp as admin_bp
    from .views.tasks import bp as tasks_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)
    app.register_blueprint(mood_bp, url_prefix="/mood")
    app.register_blueprint(diary_bp, url_prefix="/diary")
    app.register_blueprint(assessment_bp, url_prefix="/assessment")
    app.register_blueprint(healing_bp, url_prefix="/healing")
    app.register_blueprint(companion_bp, url_prefix="/companion")
    app.register_blueprint(community_bp, url_prefix="/community")
    app.register_blueprint(stats_bp, url_prefix="/stats")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")

    # 模板全局
    @app.template_filter("ago")
    def _ago(value):
        from .utils.helpers import time_ago
        return time_ago(value)

    @app.context_processor
    def inject_globals():
        from .utils.decorators import current_user
        from .services import stats_service
        try:
            me = current_user()
            streak = stats_service.streak_days(me.id) if me else 0
        except Exception:          # 数据库尚未初始化时不阻塞页面渲染
            me, streak = None, 0
        return {
            "me": me,
            "today_label": human_date(date.today()),
            "nav_streak": streak,
            "hotline": app.config.get("HOTLINE", ""),
            "chat_hourly_limit": app.config.get("CHAT_HOURLY_LIMIT", 20),
        }

    # 错误页
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html", active=""), 404

    @app.errorhandler(500)
    def server_error(e):
        try:
            db.session.rollback()
        except Exception:
            pass
        return render_template("errors/500.html", active=""), 500

    @app.errorhandler(413)
    def too_large(e):
        return render_template("errors/404.html", active="", code="413",
                               message="提交的内容有点长"), 413

    # 健康检查
    @app.route("/healthz")
    def healthz():
        return {"ok": True, "service": "xinyu"}

    # 建表 + 种子数据：flask init-db
    @app.cli.command("init-db")
    def init_db():
        from .models import User  # noqa: F401  确保模型被导入
        from .seed import seed_all
        db.create_all()
        created = seed_all()
        print("数据库初始化完成：{}，新增演示数据 {} 条".format(
            app.config["SQLALCHEMY_DATABASE_URI"], created))

    return app
