# -*- coding: utf-8 -*-
"""后台管理：数据概览、待审队列、内容增删改查与上下架。"""
from datetime import date, timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func

from ..extensions import db
from ..models.user import User
from ..models.mood import Checkin
from ..models.content import Content, Favorite
from ..models.community import Post, ChatMessage
from ..utils.constants import CONTENT_CATEGORIES
from ..utils.decorators import admin_required

bp = Blueprint("admin", __name__)

# 封面样式与内容状态的可选值
COVER_CLASSES = ["c1", "c2", "c3", "c4", "c5", "c6"]
CONTENT_STATUS = [("published", "已上架"), ("pending", "待审核"), ("offline", "已下架")]


@bp.route("/")
@admin_required
def dashboard():
    today = date.today()
    active_users = User.query.filter(User.is_active == True).count()  # noqa: E712
    today_checkins = Checkin.query.filter_by(checkin_date=today).count()
    checkin_rate = int(round(today_checkins * 100.0 / active_users)) if active_users else 0
    pending = Post.query.filter_by(status="pending") \
        .order_by(Post.created_at.desc()).limit(8).all()
    risk_events = ChatMessage.query.filter(ChatMessage.risk_flag == True).count()  # noqa: E712
    contents = Content.query.order_by(Content.created_at.desc()).all()
    published = Content.query.filter_by(status="published").count()
    total_contents = Content.query.count()
    return render_template(
        "admin/dashboard.html", active="admin",
        stats={"active_users": active_users, "checkin_rate": checkin_rate,
               "pending": Post.query.filter_by(status="pending").count(),
               "risk_events": risk_events},
        pending=pending, contents=contents,
        content_stats={"total": total_contents, "published": published},
        today=today,
    )


@bp.route("/post/<int:post_id>/<action>", methods=["POST"])
@admin_required
def review_post(post_id, action):
    post = Post.query.get_or_404(post_id)
    if action == "approve":
        post.status = "published"
        flash("已通过，帖子恢复可见", "ok")
    elif action == "hide":
        post.status = "hidden"
        flash("已隐藏该帖子", "ok")
    else:
        flash("未知操作", "warn")
    db.session.commit()
    return redirect(url_for("admin.dashboard"))


@bp.route("/content/<int:content_id>/<action>", methods=["POST"])
@admin_required
def toggle_content(content_id, action):
    item = Content.query.get_or_404(content_id)
    if action == "publish":
        item.status = "published"
        flash("已上架《{}》".format(item.title), "ok")
    elif action == "offline":
        item.status = "offline"
        flash("已下架《{}》".format(item.title), "ok")
    db.session.commit()
    return redirect(url_for("admin.dashboard"))


@bp.route("/content/new", methods=["GET", "POST"])
@bp.route("/content/<int:content_id>/edit", methods=["GET", "POST"])
@admin_required
def content_form(content_id=None):
    """内容新增 / 编辑：GET 渲染表单，POST 校验后写入。"""
    item = Content.query.get_or_404(content_id) if content_id else None
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        category = (request.form.get("category") or "").strip()
        cover_class = (request.form.get("cover_class") or "c1").strip()
        status = (request.form.get("status") or "published").strip()
        description = (request.form.get("description") or "").strip()
        media_url = (request.form.get("media_url") or "").strip()
        try:
            duration = int(request.form.get("duration_min") or 6)
        except ValueError:
            duration = 0

        errors = []
        if not title:
            errors.append("标题不能为空")
        elif len(title) > 120:
            errors.append("标题不能超过 120 字")
        if category not in CONTENT_CATEGORIES:
            errors.append("请选择合法分类")
        if cover_class not in COVER_CLASSES:
            errors.append("封面样式不合法")
        if status not in [s for s, _ in CONTENT_STATUS]:
            errors.append("状态不合法")
        if duration < 1 or duration > 180:
            errors.append("时长需在 1-180 分钟之间")
        if media_url and not media_url.startswith("/static/"):
            errors.append("音频地址需以 /static/ 开头")

        if errors:
            for msg in errors:
                flash(msg, "warn")
            return render_template(
                "admin/content_form.html", active="admin", item=item,
                categories=CONTENT_CATEGORIES, covers=COVER_CLASSES,
                statuses=CONTENT_STATUS,
                form={"title": title, "category": category, "cover_class": cover_class,
                      "status": status, "description": description,
                      "media_url": media_url, "duration_min": duration},
            )

        is_new = item is None
        if is_new:
            item = Content()
            db.session.add(item)
        item.title = title
        item.category = category
        item.cover_class = cover_class
        item.status = status
        item.description = description
        item.media_url = media_url
        item.duration_min = duration
        db.session.commit()
        flash("已{}《{}》".format("新增" if is_new else "更新", item.title), "ok")
        return redirect(url_for("admin.dashboard"))

    form = {"title": item.title if item else "", "category": item.category if item else CONTENT_CATEGORIES[0],
            "cover_class": item.cover_class if item else "c1",
            "status": item.status if item else "published",
            "description": item.description if item else "",
            "media_url": item.media_url if item else "",
            "duration_min": item.duration_min if item else 6}
    return render_template(
        "admin/content_form.html", active="admin", item=item,
        categories=CONTENT_CATEGORIES, covers=COVER_CLASSES,
        statuses=CONTENT_STATUS, form=form,
    )


@bp.route("/content/<int:content_id>/delete", methods=["POST"])
@admin_required
def delete_content(content_id):
    """删除内容：先清理收藏关联，避免外键残留。"""
    item = Content.query.get_or_404(content_id)
    Favorite.query.filter_by(content_id=item.id).delete()
    title = item.title
    db.session.delete(item)
    db.session.commit()
    flash("已删除《{}》".format(title), "ok")
    return redirect(url_for("admin.dashboard"))
