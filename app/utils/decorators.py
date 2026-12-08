# -*- coding: utf-8 -*-
"""登录校验、管理员校验与简单频率限制装饰器。"""
from functools import wraps

from flask import session, redirect, url_for, request, jsonify, flash, current_app

from ..models.user import User


def current_user():
    """从 session 读取当前用户；未登录返回 None。"""
    uid = session.get("uid")
    if not uid:
        return None
    return User.query.get(uid)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("uid"):
            if request.path.startswith("/api/") or request.is_json:
                return jsonify({"ok": False, "message": "请先登录"}), 401
            flash("请先登录后再继续", "warn")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return redirect(url_for("auth.login", next=request.path))
        if user.role != "admin":
            flash("该页面仅对管理员开放", "warn")
            return redirect(url_for("main.index"))
        return view(*args, **kwargs)
    return wrapper


def rate_limited(view):
    """轻量频率限制：基于 session 计数，避免额外依赖 Redis。"""
    @wraps(view)
    def wrapper(*args, **kwargs):
        limit = current_app.config.get("CHAT_HOURLY_LIMIT", 20)
        bucket = session.get("chat_bucket") or {}
        hour = request.args.get("_h") or ""
        import time
        key = time.strftime("%Y%m%d%H")
        if bucket.get("hour") != key:
            bucket = {"hour": key, "count": 0}
        if bucket.get("count", 0) >= limit:
            return jsonify({"ok": False, "message": "这一小时说得够多了，先休息一下吧"}), 429
        bucket["count"] = bucket.get("count", 0) + 1
        session["chat_bucket"] = bucket
        return view(*args, **kwargs)
    return wrapper
