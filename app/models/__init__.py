# -*- coding: utf-8 -*-
"""模型包：集中导入，便于 db.create_all() 发现全部表。"""
from .user import User
from .mood import Checkin
from .diary import Diary
from .assessment import Scale, ScaleQuestion, ScaleRecord
from .content import Content, Favorite
from .community import Post, PostComment, PostLike, ChatMessage
from .task import TaskTemplate, TaskLog

__all__ = [
    "User", "Checkin", "Diary",
    "Scale", "ScaleQuestion", "ScaleRecord",
    "Content", "Favorite",
    "Post", "PostComment", "PostLike", "ChatMessage",
    "TaskTemplate", "TaskLog",
]
