# -*- coding: utf-8 -*-
from datetime import datetime

from werkzeug.security import generate_password_hash, check_password_hash

from ..extensions import db


class User(db.Model):
    """用户表：前台用户与后台管理员共用一张表，用 role 区分。"""
    __tablename__ = "users"
    __table_args__ = {"mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    nickname = db.Column(db.String(32), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_char = db.Column(db.String(2), default="风")
    role = db.Column(db.String(16), default="user", nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    daily_reminder = db.Column(db.Boolean, default=True)
    show_alias = db.Column(db.Boolean, default=True)
    treehole_alias = db.Column(db.String(16), default="松针")
    created_at = db.Column(db.DateTime, default=datetime.now)
    last_login_at = db.Column(db.DateTime)

    checkins = db.relationship("Checkin", backref="user", lazy="dynamic",
                               cascade="all, delete-orphan")
    diaries = db.relationship("Diary", backref="user", lazy="dynamic",
                              cascade="all, delete-orphan")

    # ---------- 密码 ----------
    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    @property
    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return "<User {}>".format(self.username)
