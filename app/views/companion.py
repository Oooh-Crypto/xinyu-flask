# -*- coding: utf-8 -*-
"""AI 陪伴：会话读取、发送消息、清空会话。"""
from flask import (Blueprint, render_template, request, jsonify, current_app,
                   session)

from ..extensions import db
from ..models.community import ChatMessage
from ..services import chat_service
from ..utils.decorators import login_required, current_user, rate_limited

bp = Blueprint("companion", __name__)


@bp.route("/")
@login_required
def index():
    user = current_user()
    messages = ChatMessage.query.filter_by(user_id=user.id) \
        .order_by(ChatMessage.created_at.asc()).limit(40).all()
    return render_template("companion/index.html", active="companion",
                           messages=messages)


@bp.route("/send", methods=["POST"])
@login_required
@rate_limited
def send():
    user = current_user()
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    limit = current_app.config.get("CHAT_MAX_LENGTH", 500)
    if not text:
        return jsonify({"ok": False, "message": "说点什么再发送吧"}), 400
    if len(text) > limit:
        return jsonify({"ok": False, "message": "一次最多 {} 个字".format(limit)}), 400

    reply, risky = chat_service.reply(text)
    db.session.add(ChatMessage(user_id=user.id, role="user", content=text,
                               risk_flag=risky))
    db.session.add(ChatMessage(user_id=user.id, role="bot", content=reply,
                               risk_flag=risky))
    db.session.commit()
    return jsonify({"ok": True, "reply": reply, "risk": risky})


@bp.route("/clear", methods=["POST"])
@login_required
def clear():
    user = current_user()
    ChatMessage.query.filter_by(user_id=user.id).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"ok": True})
