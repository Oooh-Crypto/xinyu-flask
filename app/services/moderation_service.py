# -*- coding: utf-8 -*-
"""社区内容审核：风险词检测、举报计数与状态流转。"""
from ..utils.constants import RISK_WORDS


def screen(text):
    text = text or ""
    for w in RISK_WORDS:
        if w in text:
            return w
    return ""


def initial_status(text):
    """命中风险表述进入待审（仅自己与管理员可见），否则直接发布。"""
    return ("pending", screen(text)) if screen(text) else ("published", "")
