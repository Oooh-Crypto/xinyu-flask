# -*- coding: utf-8 -*-
"""账号与认证：注册、登录、退出、密码重置 / 修改。"""
from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash)

from ..extensions import db
from ..models.user import User
from ..utils.decorators import current_user, login_required

bp = Blueprint("auth", __name__)


def _safe_next(target):
    if not target:
        return None
    if target.startswith("/") and not target.startswith("//"):
        return target
    return None


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("main.index"))
    if request.method == "POST":
        account = (request.form.get("account") or "").strip()
        password = request.form.get("password") or ""
        user = User.query.filter(
            (User.username == account) | (User.email == account)).first()
        if not user or not user.check_password(password):
            flash("账号或密码不正确", "warn")
            return render_template("auth/login.html", active="login", account=account), 400
        if not user.is_active:
            flash("该账号已停用，请联系管理员", "warn")
            return render_template("auth/login.html", active="login"), 403
        session.clear()
        session["uid"] = user.id
        session.permanent = True
        from datetime import datetime
        user.last_login_at = datetime.now()
        db.session.commit()
        flash("欢迎回来，{}".format(user.nickname), "ok")
        return redirect(_safe_next(request.args.get("next")) or url_for("main.index"))
    return render_template("auth/login.html", active="login")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("main.index"))
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        nickname = (request.form.get("nickname") or "").strip() or username
        email = (request.form.get("email") or "").strip()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm") or ""
        errors = []
        if len(username) < 3 or len(username) > 20:
            errors.append("用户名需 3–20 个字符")
        if not email or "@" not in email:
            errors.append("请填写正确的邮箱")
        if len(password) < 6:
            errors.append("密码至少 6 位")
        if password != confirm:
            errors.append("两次输入的密码不一致")
        if User.query.filter_by(username=username).first():
            errors.append("这个用户名已经被使用了")
        if User.query.filter_by(email=email).first():
            errors.append("这个邮箱已经注册过了")
        if errors:
            return render_template("auth/register.html", active="login",
                                   errors=errors, form=request.form), 400

        user = User(username=username, nickname=nickname[:32], email=email,
                    avatar_char=nickname[0], treehole_alias="松针")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        session.clear()
        session["uid"] = user.id
        session.permanent = True
        flash("账号已创建，先记录今天的心情吧", "ok")
        return redirect(url_for("mood.checkin"))
    return render_template("auth/register.html", active="login")


@bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    flash("已退出登录", "ok")
    return redirect(url_for("auth.login"))


@bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    sent = False
    if request.method == "POST":
        email = (request.form.get("email") or "").strip()
        # 演示环境不发送真实邮件，仅提示流程
        sent = True
        flash("如果 {} 已注册，重置链接会在 10 分钟内送达".format(email or "该邮箱"), "ok")
    return render_template("auth/reset_password.html", active="login", sent=sent)


@bp.route("/password", methods=["POST"])
@login_required
def change_password():
    user = current_user()
    old = request.form.get("old_password") or ""
    new = request.form.get("new_password") or ""
    confirm = request.form.get("confirm_password") or ""
    if not user.check_password(old):
        flash("原密码不正确", "warn")
    elif len(new) < 6:
        flash("新密码至少 6 位", "warn")
    elif new != confirm:
        flash("两次输入的新密码不一致", "warn")
    else:
        user.set_password(new)
        db.session.commit()
        flash("密码已更新", "ok")
    return redirect(url_for("main.profile"))
