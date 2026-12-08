# -*- coding: utf-8 -*-
from datetime import datetime

from ..extensions import db


class Content(db.Model):
    """疗愈内容：音频 / 短文，含六大分类与上下架状态。"""
    __tablename__ = "contents"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(24), nullable=False)
    duration_min = db.Column(db.Integer, default=6)
    cover_class = db.Column(db.String(8), default="c1")
    description = db.Column(db.String(255), default="")
    media_url = db.Column(db.String(255), default="")
    status = db.Column(db.String(16), default="published")   # published / pending / offline
    play_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Favorite(db.Model):
    """收藏表：用户 × 内容 唯一。"""
    __tablename__ = "favorites"
    __table_args__ = (
        db.UniqueConstraint("user_id", "content_id", name="uq_favorite"),
        {"mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    content_id = db.Column(db.Integer, db.ForeignKey("contents.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
