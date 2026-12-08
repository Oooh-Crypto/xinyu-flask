# -*- coding: utf-8 -*-
"""数据统计：连续记录、周均情绪、近七天走势（含断点）。"""
from datetime import date, timedelta

from ..models.mood import Checkin
from ..models.diary import Diary
from ..models.assessment import ScaleRecord
from ..utils.helpers import today, last_n_days, month_day


CHART_W, CHART_H = 720, 220
X_START, X_STEP, X_END = 70, 92, 690
Y_TOP, Y_STEP = 40, 45          # 分值 5 → 40，4 → 85，3 → 130，2 → 175


def day_checkin(user_id, d=None):
    d = d or today()
    return Checkin.query.filter_by(user_id=user_id, checkin_date=d).first()


def streak_days(user_id):
    """从今天（或昨天）往前数连续打卡天数。"""
    rows = Checkin.query.filter_by(user_id=user_id) \
        .order_by(Checkin.checkin_date.desc()).limit(120).all()
    if not rows:
        return 0
    dates = {r.checkin_date for r in rows}
    anchor = today()
    if anchor not in dates:
        anchor = anchor - timedelta(days=1)
        if anchor not in dates:
            return 0
    count, cursor = 0, anchor
    while cursor in dates:
        count += 1
        cursor -= timedelta(days=1)
    return count


def week_avg(user_id, anchor=None):
    days = last_n_days(7, anchor)
    scores = [c.mood_score for c in Checkin.query.filter(
        Checkin.user_id == user_id, Checkin.checkin_date.in_(days)).all()]
    if not scores:
        return 0
    return round(sum(scores) / float(len(scores)), 1)


def last_sleep(user_id):
    row = Checkin.query.filter_by(user_id=user_id).order_by(Checkin.checkin_date.desc()).first()
    return row.sleep_hours if row and row.sleep_hours else 0


def series(user_id, days=7):
    """返回近 N 天的打卡序列：缺失日期 score 为 None。"""
    dates = last_n_days(days)
    rows = {c.checkin_date: c for c in Checkin.query.filter(
        Checkin.user_id == user_id, Checkin.checkin_date.in_(dates)).all()}
    out = []
    for i, d in enumerate(dates):
        item = rows.get(d)
        out.append({
            "date": d,
            "label": month_day(d),
            "score": item.mood_score if item else None,
            "emotion": item.emotion if item else "",
            "x": X_START + i * ((X_END - X_START) / max(1, days - 1)) if days > 1 else X_START,
            "y": (CHART_H - 5 - (Y_STEP * (item.mood_score - 1))) if item else None,
        })
    return out


def chart_payload(user_id, days=7):
    """生成折线图需要的分段路径、点坐标、峰值。"""
    pts = series(user_id, days)
    segments, current = [], []
    for p in pts:
        if p["score"] is None:
            if current:
                segments.append(current)
                current = []
            continue
        current.append({"x": round(p["x"], 1), "y": p["y"],
                        "label": p["label"], "score": p["score"]})
    if current:
        segments.append(current)

    paths = []
    for seg in segments:
        d = "M{} {}".format(seg[0]["x"], seg[0]["y"])
        for p in seg[1:]:
            d += "L{} {}".format(p["x"], p["y"])
        paths.append(d)

    peak = max([p for p in pts if p["score"]], key=lambda x: x["score"], default=None)
    labels = [{"x": round(p["x"], 1), "text": p["label"]} for p in pts]
    return {
        "points": [p for p in pts if p["score"]],
        "paths": paths,
        "labels": labels,
        "peak": peak,
        "empty": not paths,
    }


def summary(user_id):
    return {
        "checkin_days": Checkin.query.filter_by(user_id=user_id).count(),
        "diary_count": Diary.query.filter_by(user_id=user_id, deleted_at=None).count(),
        "record_count": ScaleRecord.query.filter_by(user_id=user_id).count(),
        "streak": streak_days(user_id),
    }


def calendar_month(user_id, year, month):
    """情绪日历：返回当月每一天的打卡情况，供统计页渲染。"""
    import calendar
    from datetime import datetime as _dt
    cal = calendar.Calendar(firstweekday=0)
    dates = [d for d in cal.itermonthdates(year, month)]
    rows = {c.checkin_date: c for c in Checkin.query.filter(
        Checkin.user_id == user_id,
        Checkin.checkin_date >= dates[0],
        Checkin.checkin_date <= dates[-1]).all()}
    out = []
    for d in dates:
        item = rows.get(d)
        out.append({
            "day": d.day,
            "in_month": d.month == month,
            "score": item.mood_score if item else None,
            "emotion": item.emotion if item else "",
            "is_today": d == today(),
        })
    return out
