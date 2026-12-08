# -*- coding: utf-8 -*-
"""成长任务：微行动模板与用户每日完成记录。

设计要点：
- 任务模板与完成记录分离，模板可复用，记录按 (用户, 模板, 日期) 唯一；
- 完成动作幂等：重复点击只切换状态，不产生重复行；
- 积分只用于自我反馈，不做排名，避免引入竞争压力。
"""
from datetime import date, datetime

from ..extensions import db


class TaskTemplate(db.Model):
    """微行动模板：一件 5—15 分钟内可以完成的小事。"""
    __tablename__ = "task_templates"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(24), unique=True, nullable=False)
    title = db.Column(db.String(64), nullable=False)
    detail = db.Column(db.String(200), default="")
    category = db.Column(db.String(16), nullable=False, default="觉察")  # 身体/联结/秩序/觉察
    minutes = db.Column(db.Integer, default=5)          # 预计耗时（分钟）
    points = db.Column(db.Integer, default=2)           # 完成可得积分
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    logs = db.relationship("TaskLog", backref="template", lazy="dynamic",
                           cascade="all, delete-orphan")

    def brief(self):
        """列表页用的简版字典，避免模板直接读模型字段。"""
        return {"id": self.id, "title": self.title, "detail": self.detail,
                "category": self.category, "minutes": self.minutes,
                "points": self.points}


class TaskLog(db.Model):
    """某用户某天对某个模板的完成记录，一天一条，可取消。"""
    __tablename__ = "task_logs"
    __table_args__ = (
        db.UniqueConstraint("user_id", "template_id", "log_date",
                            name="uq_task_user_tpl_date"),
        {"mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),
                        nullable=False, index=True)
    template_id = db.Column(db.Integer, db.ForeignKey("task_templates.id"),
                            nullable=False)
    log_date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    done = db.Column(db.Boolean, default=False)
    done_at = db.Column(db.DateTime)                    # 取消完成时清空
    created_at = db.Column(db.DateTime, default=datetime.now)

    def mark(self, done):
        """切换完成状态，同步维护完成时间，保证两处数据一致。"""
        self.done = bool(done)
        self.done_at = datetime.now() if self.done else None
        return self
