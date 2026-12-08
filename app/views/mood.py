# -*- coding: utf-8 -*-
"""情绪打卡与统计页。"""
from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash

from ..extensions import db
from ..models.mood import Checkin
from ..services import stats_service, recommend_service
from ..utils.constants import MOODS, EMOTIONS
from ..utils.decorators import login_required, current_user
from ..utils.helpers import mood_of

bp = Blueprint("mood", __name__)


@bp.route("/checkin", methods=["GET", "POST"])
@login_required
def checkin():
    user = current_user()
    today_ck = stats_service.day_checkin(user.id)

    if request.method == "POST":
        score = request.form.get("mood_score", type=int)
        emotion = (request.form.get("emotion") or "").strip()
        note = (request.form.get("note") or "").strip()[:500]
        tags = ",".join(request.form.getlist("tags"))[:120]
        sleep = request.form.get("sleep_hours", type=float) or 0
        if not score or score < 1 or score > 5:
            flash("先选一个最接近的情绪分值", "warn")
            return redirect(url_for("mood.checkin"))
        if not emotion:
            flash("再选一个主要情绪", "warn")
            return redirect(url_for("mood.checkin"))
        if today_ck:
            today_ck.mood_score = score
            today_ck.emotion = emotion
            today_ck.note = note
            today_ck.tags = tags
            today_ck.sleep_hours = sleep
        else:
            db.session.add(Checkin(user_id=user.id, checkin_date=date.today(),
                                   mood_score=score, emotion=emotion, note=note,
                                   tags=tags, sleep_hours=sleep))
        db.session.commit()
        flash("今天的情绪已经记下了", "ok")
        return redirect(url_for("mood.checkin"))

    rec = None
    if today_ck:
        from ..utils.constants import EMOTION_MAP
        rec = {
            "tip": "{}的时候，先不用急着解决什么。{}，会比硬撑更有用。".format(
                today_ck.emotion, EMOTION_MAP.get(today_ck.emotion, {}).get("tip", "")),
            "advice": "推荐：" + EMOTION_MAP.get(today_ck.emotion, {}).get("tip", ""),
        }
    return render_template(
        "mood/checkin.html", active="checkin",
        today_ck=today_ck, rec=rec,
        moods=MOODS, emotions=EMOTIONS,
        chart=stats_service.chart_payload(user.id),
        streak=stats_service.streak_days(user.id),
        week_avg=stats_service.week_avg(user.id),
        mood=mood_of(today_ck.mood_score) if today_ck else None,
    )
