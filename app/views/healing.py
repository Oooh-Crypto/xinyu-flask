# -*- coding: utf-8 -*-
"""疗愈内容库：分类筛选、收藏、播放计数。"""
from flask import Blueprint, render_template, request, jsonify

from ..extensions import db
from ..models.content import Content, Favorite
from ..services import recommend_service
from ..utils.constants import CONTENT_CATEGORIES
from ..utils.decorators import login_required, current_user

bp = Blueprint("healing", __name__)


@bp.route("/")
@login_required
def index():
    user = current_user()
    cat = (request.args.get("cat") or "全部").strip()
    query = Content.query.filter_by(status="published")
    if cat != "全部":
        query = query.filter_by(category=cat)
    items = query.order_by(Content.id).all()
    fav_ids = {f.content_id for f in Favorite.query.filter_by(user_id=user.id).all()}
    return render_template("healing/index.html", active="healing",
                           items=items, cat=cat, categories=CONTENT_CATEGORIES,
                           fav_ids=fav_ids)


@bp.route("/<int:content_id>/favorite", methods=["POST"])
@login_required
def favorite(content_id):
    user = current_user()
    item = Content.query.get_or_404(content_id)
    now_fav = recommend_service.toggle_favorite(user.id, item.id)
    return jsonify({"ok": True, "favorite": now_fav,
                    "message": "已加入收藏" if now_fav else "已取消收藏"})


@bp.route("/<int:content_id>/play", methods=["POST"])
@login_required
def play(content_id):
    item = Content.query.get_or_404(content_id)
    item.play_count = (item.play_count or 0) + 1
    db.session.commit()
    return jsonify({"ok": True, "play_count": item.play_count})
