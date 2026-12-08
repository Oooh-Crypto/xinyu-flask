# -*- coding: utf-8 -*-
from datetime import datetime

from ..extensions import db


class Post(db.Model):
    """树洞帖子：匿名花名发布，审核状态控制可见性。"""
    __tablename__ = "posts"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    alias = db.Column(db.String(16), default="松针")
    avatar_key = db.Column(db.String(8), default="a1")
    title = db.Column(db.String(120), default="")
    content = db.Column(db.Text, nullable=False)
    tags = db.Column(db.String(120), default="")
    like_count = db.Column(db.Integer, default=0)
    report_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(16), default="published")   # published / pending / hidden
    risk_hit = db.Column(db.String(64), default="")
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)

    comments = db.relationship("PostComment", backref="post", lazy="dynamic",
                               cascade="all, delete-orphan")


class PostComment(db.Model):
    __tablename__ = "post_comments"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)
    alias = db.Column(db.String(16), default="晚风")
    content = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)


class PostLike(db.Model):
    __tablename__ = "post_likes"
    __table_args__ = (
        db.UniqueConstraint("post_id", "user_id", name="uq_post_like"),
        {"mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)


class ChatMessage(db.Model):
    """AI 陪伴消息：按用户隔离存储，risk_flag 供后台跟进。"""
    __tablename__ = "chat_messages"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    role = db.Column(db.String(8), default="user")     # user / bot
    content = db.Column(db.Text, nullable=False)
    risk_flag = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)
