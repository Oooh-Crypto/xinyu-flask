# -*- coding: utf-8 -*-
from datetime import datetime

from ..extensions import db


class Diary(db.Model):
    """心情日记：默认仅自己可见，软删除后进入回收站保留 30 天。"""
    __tablename__ = "diaries"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)
    tags = db.Column(db.String(120), default="")
    is_pinned = db.Column(db.Boolean, default=False)
    is_private = db.Column(db.Boolean, default=True)
    deleted_at = db.Column(db.DateTime, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    def __repr__(self):
        return "<Diary {}>".format(self.title)
