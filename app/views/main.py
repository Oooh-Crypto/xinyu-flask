# -*- coding: utf-8 -*-
"""首页仪表盘、关于页、个人中心。"""
import json
from datetime import date

from flask import (Blueprint, render_template, render_template_string,
                   Response, url_for, request, flash, redirect)
from flask import current_app

from ..extensions import db
from ..models.diary import Diary
from ..models.mood import Checkin
from ..models.assessment import ScaleRecord
from ..services import stats_service, recommend_service
from ..utils.helpers import mood_of
from ..utils.decorators import login_required, current_user

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
def index():
    user = current_user()
    today_ck = stats_service.day_checkin(user.id)
    emotion = today_ck.emotion if today_ck else ""
    recs = recommend_service.for_emotion(emotion)
    return render_template(
        "main/index.html",
        active="home",
        today_ck=today_ck,
        recs=recs,
        streak=stats_service.streak_days(user.id),
        week_avg=stats_service.week_avg(user.id),
        sleep=stats_service.last_sleep(user.id),
        chart=stats_service.chart_payload(user.id),
        mood=mood_of(today_ck.mood_score) if today_ck else None,
    )


@bp.route("/about")
def about():
    return render_template("main/about.html", active="about")


@bp.route("/profile")
@login_required
def profile():
    user = current_user()
    return render_template(
        "main/profile.html",
        active="me",
        stats=stats_service.summary(user.id),
        recent_records=ScaleRecord.query.filter_by(user_id=user.id)
        .order_by(ScaleRecord.created_at.desc()).limit(3).all(),
    )


@bp.route("/profile/preferences", methods=["POST"])
@login_required
def save_preferences():
    user = current_user()
    user.daily_reminder = bool(request.form.get("daily_reminder"))
    user.show_alias = bool(request.form.get("show_alias"))
    db.session.commit()
    flash("偏好已保存", "ok")
    return redirect(url_for("main.profile"))


@bp.route("/profile/export")
@login_required
def export_data():
    """导出打卡、日记与测评记录为 JSON（对应思维导图的“数据导出”）。"""
    user = current_user()
    payload = {
        "user": {"username": user.username, "nickname": user.nickname,
                 "email": user.email, "joined": user.created_at.strftime("%Y-%m-%d")},
        "checkins": [{
            "date": c.checkin_date.strftime("%Y-%m-%d"),
            "score": c.mood_score, "emotion": c.emotion,
            "tags": c.tags, "note": c.note, "sleep": c.sleep_hours,
        } for c in Checkin.query.filter_by(user_id=user.id).order_by(Checkin.checkin_date).all()],
        "diaries": [{
            "title": d.title, "content": d.content, "tags": d.tags,
            "created_at": d.created_at.strftime("%Y-%m-%d %H:%M"),
        } for d in Diary.query.filter_by(user_id=user.id, deleted_at=None).all()],
        "assessments": [{
            "scale": r.scale.name if r.scale else "",
            "score": r.total_score, "level": r.level,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M"),
        } for r in ScaleRecord.query.filter_by(user_id=user.id).all()],
    }
    body = json.dumps(payload, ensure_ascii=False, indent=2)
    return Response(body, mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=xinyu-data.json"})
