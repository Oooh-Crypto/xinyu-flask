# -*- coding: utf-8 -*-
from datetime import datetime, date

from ..extensions import db


class Checkin(db.Model):
    """情绪打卡：一个用户一天一条，可修改。"""
    __tablename__ = "checkins"
    __table_args__ = (
        db.UniqueConstraint("user_id", "checkin_date", name="uq_checkin_user_date"),
        {"mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    checkin_date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    mood_score = db.Column(db.SmallInteger, nullable=False)          # 1-5
    emotion = db.Column(db.String(16), nullable=False)               # 主要情绪
    tags = db.Column(db.String(120), default="")                     # 逗号分隔
    note = db.Column(db.String(500), default="")
    sleep_hours = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return "<Checkin {} {}>".format(self.user_id, self.checkin_date)
