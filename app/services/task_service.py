# -*- coding: utf-8 -*-
"""成长任务服务：每日任务选取、完成切换与统计。

每日任务用“日期 + 用户”做确定性轮转：同一天多次进入结果一致，
不同用户、不同日期拿到的组合不同，无需额外随机表。
"""
from datetime import date, datetime, timedelta

from sqlalchemy import func

from ..extensions import db
from ..models.task import TaskTemplate, TaskLog

DAILY_COUNT = 3          # 每天推荐 3 件小事，避免任务清单造成压迫感


def active_templates():
    """全部启用模板，按 id 排序保证轮转结果稳定。"""
    return (TaskTemplate.query.filter_by(is_active=True)
            .order_by(TaskTemplate.id).all())


def pick_daily(user_id, day=None):
    """按日期轮转挑选当日模板。

    以“距固定起点的天数 + 用户 id”为步长，在模板环上取连续 N 个，
    用户之间错开，日期之间推进，计算量与模板数量无关。
    """
    day = day or date.today()
    templates = active_templates()
    if not templates:
        return []
    n = len(templates)
    step = (day - date(2026, 1, 1)).days + int(user_id or 0)
    start = step % n
    count = min(DAILY_COUNT, n)
    return [templates[(start + i) % n] for i in range(count)]


def logs_of(user_id, day=None):
    """某日全部完成记录，键为模板 id，便于 O(1) 查询状态。"""
    day = day or date.today()
    rows = TaskLog.query.filter_by(user_id=user_id, log_date=day).all()
    return {r.template_id: r for r in rows}


def daily_tasks(user_id, day=None):
    """页面数据：当日任务卡片 + 完成进度。"""
    day = day or date.today()
    picked = pick_daily(user_id, day)
    logs = logs_of(user_id, day)
    items = []
    done_count = 0
    for tpl in picked:
        log = logs.get(tpl.id)
        done = bool(log and log.done)
        done_count += 1 if done else 0
        item = tpl.brief()
        item.update({"done": done,
                     "done_at": log.done_at.strftime("%H:%M") if done and log.done_at else ""})
        items.append(item)
    return {"date": day, "items": items, "done": done_count,
            "total": len(items),
            "percent": int(round(done_count * 100.0 / len(items))) if items else 0}


def toggle(user_id, template_id, day=None):
    """切换完成状态（幂等）。

    记录不存在且要标记完成时才插入；取消不存在的记录直接返回，
    避免无意义的空行。返回今日进度供前端局部刷新。
    """
    day = day or date.today()
    tpl = TaskTemplate.query.get(template_id)
    if not tpl or not tpl.is_active:
        return None
    log = TaskLog.query.filter_by(user_id=user_id, template_id=template_id,
                                  log_date=day).first()
    if log is None:
        log = TaskLog(user_id=user_id, template_id=template_id, log_date=day)
        db.session.add(log)
    log.mark(not log.done)
    db.session.commit()
    today = daily_tasks(user_id, day)
    return {"done": log.done, "done_count": today["done"],
            "percent": today["percent"], "points": day_points(user_id, day)}


def day_points(user_id, day=None):
    """当日积分：仅统计已完成记录，取消后自动扣回。"""
    day = day or date.today()
    total = (db.session.query(func.coalesce(func.sum(TaskTemplate.points), 0))
             .join(TaskLog, TaskLog.template_id == TaskTemplate.id)
             .filter(TaskLog.user_id == user_id,
                     TaskLog.log_date == day,
                     TaskLog.done.is_(True)).scalar())
    return int(total or 0)


def summary(user_id, days=7):
    """统计：累计完成、连续天数、近 N 天完成数。

    连续天数以“当天至少完成一件”为有效；今天还没完成时回退到昨天，
    与情绪打卡的连续天数口径保持一致。
    """
    rows = (db.session.query(TaskLog.log_date, func.count(TaskLog.id))
            .filter(TaskLog.user_id == user_id, TaskLog.done.is_(True))
            .group_by(TaskLog.log_date)
            .order_by(TaskLog.log_date.desc()).limit(120).all())
    counts = {d: c for d, c in rows}
    total_done = sum(counts.values())

    today = date.today()
    anchor = today if today in counts else today - timedelta(days=1)
    streak = 0
    cursor = anchor
    while cursor in counts:
        streak += 1
        cursor -= timedelta(days=1)

    trend = []
    for i in range(days - 1, -1, -1):
        d = today - timedelta(days=i)
        trend.append({"date": d.isoformat(), "label": d.strftime("%m/%d"),
                      "count": int(counts.get(d, 0))})
    return {"total_done": int(total_done), "streak": streak,
            "today_points": day_points(user_id), "trend": trend,
            "week_done": sum(t["count"] for t in trend)}


def seed_logs(user_id, days=6):
    """演示数据：近几天完成部分任务，让页面首次打开就有趋势可看。"""
    templates = active_templates()
    if not templates:
        return 0
    created = 0
    today = date.today()
    for i in range(days, 0, -1):
        day = today - timedelta(days=i)
        for tpl in pick_daily(user_id, day)[:2]:
            log = TaskLog(user_id=user_id, template_id=tpl.id, log_date=day,
                          done=True,
                          done_at=datetime.combine(day, datetime.min.time()))
            db.session.add(log)
            created += 1
    return created
