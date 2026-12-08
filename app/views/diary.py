# -*- coding: utf-8 -*-
"""心情日记：编辑、检索、回收站（软删除 30 天）。"""
from datetime import datetime, timedelta

from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash)

from ..extensions import db
from ..models.diary import Diary
from ..utils.constants import DIARY_TAGS
from ..utils.decorators import login_required, current_user

bp = Blueprint("diary", __name__)


@bp.route("/")
@login_required
def index():
    user = current_user()
    q = (request.args.get("q") or "").strip()
    query = Diary.query.filter_by(user_id=user.id, deleted_at=None)
    if q:
        query = query.filter(Diary.title.contains(q) | Diary.content.contains(q))
    entries = query.order_by(Diary.is_pinned.desc(), Diary.created_at.desc()).all()
    trash_count = Diary.query.filter(
        Diary.user_id == user.id, Diary.deleted_at != None).count()  # noqa: E711
    return render_template("diary/index.html", active="diary",
                           entries=entries, q=q, tags=DIARY_TAGS,
                           trash_count=trash_count)


@bp.route("/create", methods=["POST"])
@login_required
def create():
    user = current_user()
    title = (request.form.get("title") or "").strip()
    content = (request.form.get("content") or "").strip()
    tags = ",".join(request.form.getlist("tags"))[:120]
    if not title or not content:
        flash("标题和正文都写一点吧", "warn")
        return redirect(url_for("diary.index"))
    db.session.add(Diary(user_id=user.id, title=title[:120], content=content,
                         tags=tags or "日常", is_pinned=False))
    db.session.commit()
    flash("日记已保存，仅自己可见", "ok")
    return redirect(url_for("diary.index"))


@bp.route("/<int:diary_id>/delete", methods=["POST"])
@login_required
def delete(diary_id):
    user = current_user()
    entry = Diary.query.filter_by(id=diary_id, user_id=user.id).first_or_404()
    entry.deleted_at = datetime.now()
    db.session.commit()
    flash("已移入回收站，30 天内可以恢复", "ok")
    return redirect(url_for("diary.index"))


@bp.route("/<int:diary_id>/restore", methods=["POST"])
@login_required
def restore(diary_id):
    user = current_user()
    entry = Diary.query.filter_by(id=diary_id, user_id=user.id).first_or_404()
    entry.deleted_at = None
    db.session.commit()
    flash("日记已恢复", "ok")
    return redirect(url_for("diary.trash"))


@bp.route("/trash")
@login_required
def trash():
    user = current_user()
    cutoff = datetime.now() - timedelta(days=30)
    # 超过 30 天的回收站内容自动清理
    Diary.query.filter(Diary.user_id == user.id,
                       Diary.deleted_at != None,  # noqa: E711
                       Diary.deleted_at < cutoff).delete(synchronize_session=False)
    db.session.commit()
    entries = Diary.query.filter(Diary.user_id == user.id,
                                 Diary.deleted_at != None) \
        .order_by(Diary.deleted_at.desc()).all()  # noqa: E711
    return render_template("diary/trash.html", active="diary", entries=entries)
