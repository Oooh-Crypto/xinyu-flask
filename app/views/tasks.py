# -*- coding: utf-8 -*-
"""成长任务蓝图：每日微行动列表、完成切换与统计展示。"""
from flask import Blueprint, render_template, jsonify

from ..services import task_service
from ..utils.decorators import current_user, login_required

bp = Blueprint("tasks", __name__)


@bp.route("/")
@login_required
def index():
    me = current_user()
    data = task_service.daily_tasks(me.id)
    stats = task_service.summary(me.id)
    return render_template("tasks/index.html", active="tasks",
                           data=data, stats=stats)


@bp.route("/<int:template_id>/toggle", methods=["POST"])
@login_required
def toggle(template_id):
    me = current_user()
    result = task_service.toggle(me.id, template_id)
    if result is None:
        return jsonify({"ok": False, "message": "这个任务不存在或已下线"}), 404
    return jsonify({"ok": True, **result})
