# -*- coding: utf-8 -*-
"""通用工具函数：日期、格式化、情绪取值等。"""
from datetime import date, datetime, timedelta

from .constants import MOOD_MAP, EMOTION_MAP


def today():
    return date.today()


def now():
    return datetime.now()


def week_range(anchor=None):
    """返回本周一 ~ 周日的日期列表。"""
    anchor = anchor or today()
    monday = anchor - timedelta(days=anchor.weekday())
    return [monday + timedelta(days=i) for i in range(7)]


def last_n_days(n, anchor=None):
    anchor = anchor or today()
    return [anchor - timedelta(days=i) for i in range(n - 1, -1, -1)]


def human_date(d):
    """2026年12月6日 · 星期日"""
    week = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    return "{}年{}月{}日 · {}".format(d.year, d.month, d.day, week[d.weekday()])


def month_day(d):
    return "{}/{}".format(d.month, d.day)


def time_ago(value):
    """把时间显示成“刚刚 / 12 分钟前 / 今天 09:24 / 12-04”。"""
    if not value:
        return ""
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, datetime.min.time())
    delta = datetime.now() - value
    seconds = delta.total_seconds()
    if seconds < 60:
        return "刚刚"
    if seconds < 3600:
        return "{} 分钟前".format(int(seconds // 60))
    if value.date() == today():
        return "今天 {}".format(value.strftime("%H:%M"))
    if value.date() == today() - timedelta(days=1):
        return "昨天 {}".format(value.strftime("%H:%M"))
    return value.strftime("%m-%d")


def mood_of(score):
    return MOOD_MAP.get(score or 0, {"label": "未记录", "color": "#E4E9DC", "mouth": "", "tip": ""})


def emotion_of(name):
    return EMOTION_MAP.get(name or "", {"name": name or "", "color": "#C9C2B4", "tip": "", "category": ""})


def clamp(value, low, high):
    return max(low, min(high, value))


def split_tags(raw):
    if not raw:
        return []
    return [t.strip() for t in raw.replace("，", ",").split(",") if t.strip()]
