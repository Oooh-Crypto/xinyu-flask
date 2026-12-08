# -*- coding: utf-8 -*-
"""树洞社区：匿名发布、广场浏览、点赞与举报。"""
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, jsonify, abort)
from sqlalchemy import or_, and_

from ..extensions import db
from ..models.community import Post, PostLike, PostComment
from ..services import moderation_service
from ..utils.constants import TREEHOLE_TAGS
from ..utils.decorators import login_required, current_user

bp = Blueprint("community", __name__)


@bp.route("/")
@login_required
def treehole():
    user = current_user()
    posts = Post.query.filter(
        or_(Post.status == "published",
            and_(Post.status == "pending", Post.user_id == user.id))
    ).order_by(Post.created_at.desc()).limit(30).all()
    liked_ids = {p.post_id for p in PostLike.query.filter_by(user_id=user.id).all()}
    today_count = Post.query.filter(Post.status == "published").count()
    return render_template("community/treehole.html", active="treehole",
                           posts=posts, liked_ids=liked_ids,
                           tags=TREEHOLE_TAGS, today_count=today_count,
                           alias=user.treehole_alias if user.show_alias else "匿名")


@bp.route("/post", methods=["POST"])
@login_required
def create_post():
    user = current_user()
    content = (request.form.get("content") or "").strip()
    tags = ",".join(request.form.getlist("tags"))[:120]
    if not content:
        flash("写一句再发布吧", "warn")
        return redirect(url_for("community.treehole"))
    status, hit = moderation_service.initial_status(content)
    post = Post(user_id=user.id, alias=user.treehole_alias or "松针",
                avatar_key="a1", title="刚刚写下的", content=content[:2000],
                tags=tags or "# 想说说话", status=status, risk_hit=hit)
    db.session.add(post)
    db.session.commit()
    flash("已发布，进入抽样复审" if status == "pending" else "已发布", "ok")
    return redirect(url_for("community.treehole"))


@bp.route("/post/<int:post_id>/like", methods=["POST"])
@login_required
def like(post_id):
    user = current_user()
    post = Post.query.get_or_404(post_id)
    if post.status != "published":
        abort(403)
    row = PostLike.query.filter_by(post_id=post.id, user_id=user.id).first()
    if row:
        db.session.delete(row)
        post.like_count = max(0, (post.like_count or 1) - 1)
        liked = False
    else:
        db.session.add(PostLike(post_id=post.id, user_id=user.id))
        post.like_count = (post.like_count or 0) + 1
        liked = True
    db.session.commit()
    return jsonify({"ok": True, "liked": liked, "likes": post.like_count})


@bp.route("/post/<int:post_id>/report", methods=["POST"])
@login_required
def report(post_id):
    post = Post.query.get_or_404(post_id)
    post.report_count = (post.report_count or 0) + 1
    if post.report_count >= 3:
        post.status = "hidden"
    db.session.commit()
    return jsonify({"ok": True, "message": "已收到举报，我们会人工复核"})
