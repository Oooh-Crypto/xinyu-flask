# -*- coding: utf-8 -*-
from datetime import datetime

from ..extensions import db


class Scale(db.Model):
    """量表：PHQ-9 / GAD-7 / 自编量表，题目与评分规则由后台维护。"""
    __tablename__ = "scales"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(24), unique=True, nullable=False)
    name = db.Column(db.String(64), nullable=False)
    tagline = db.Column(db.String(32), default="情绪筛查")
    description = db.Column(db.String(255), default="")
    question_count = db.Column(db.Integer, default=0)
    max_score = db.Column(db.Integer, default=0)
    is_custom = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    questions = db.relationship("ScaleQuestion", backref="scale", lazy="dynamic",
                                order_by="ScaleQuestion.order_no")


class ScaleQuestion(db.Model):
    """量表题目。dim 用于结果页的四维度展示。"""
    __tablename__ = "scale_questions"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    scale_id = db.Column(db.Integer, db.ForeignKey("scales.id"), nullable=False, index=True)
    order_no = db.Column(db.Integer, nullable=False)
    text = db.Column(db.String(255), nullable=False)
    dim = db.Column(db.String(24), default="情绪低落")
    options = db.Column(db.String(255), default="完全不会,有几天,一半以上的日子,几乎每天")


class ScaleRecord(db.Model):
    """一次测评记录：答案 JSON + 总分 + 等级，用于趋势对比与报告。"""
    __tablename__ = "scale_records"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    scale_id = db.Column(db.Integer, db.ForeignKey("scales.id"), nullable=False, index=True)
    answers = db.Column(db.Text, default="[]")
    total_score = db.Column(db.Integer, default=0)
    level = db.Column(db.String(24), default="mild")
    dims = db.Column(db.Text, default="[]")
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)

    scale = db.relationship("Scale")

    def __repr__(self):
        return "<ScaleRecord {} {}>".format(self.scale_id, self.total_score)
