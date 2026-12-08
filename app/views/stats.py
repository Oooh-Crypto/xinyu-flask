# -*- coding: utf-8 -*-
"""数据看板：情绪日历 + 趋势分析。"""
from datetime import date

from flask import Blueprint, render_template

from ..services import stats_service
from ..utils.decorators import login_required, current_user

bp = Blueprint("stats", __name__)


@bp.route("/")
@bp.route("/calendar")
@login_required
def dashboard():
    user = current_user()
    return render_template(
        "stats/dashboard.html", active="stats",
        today_ck=stats_service.day_checkin(user.id),
        chart=stats_service.chart_payload(user.id, 14),
        week_avg=stats_service.week_avg(user.id),
        streak=stats_service.streak_days(user.id),
        summary=stats_service.summary(user.id),
        calendar=stats_service.calendar_month(user.id, date.today().year, date.today().month),
        month_label="{} 年 {} 月".format(date.today().year, date.today().month),
    )
