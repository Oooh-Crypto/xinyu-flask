# -*- coding: utf-8 -*-
"""AI 陪伴：规则化回复 + 危机表述拦截 + 频次控制。

这里刻意不接大模型：先把“安全边界、频次、隔离存储”跑通，
后续只要把 reply() 换成真实模型调用即可。
"""
from ..utils.constants import RISK_WORDS


def detect_risk(text):
    text = text or ""
    for w in RISK_WORDS:
        if w in text:
            return w
    return ""


def reply(text):
    """返回 (回复文本, 是否命中风险)。"""
    text = text or ""
    hit = detect_risk(text)
    if hit:
        return (
            "我很在意你刚才说的话。现在先不要一个人待着：联系身边可信任的人，"
            "或者直接拨打 120 / 学校心理中心电话。这里的对话不能替代紧急帮助。",
            True,
        )
    if "睡" in text:
        return (
            "睡不好时，先别要求自己“必须睡着”。把灯调暗，做四轮缓慢呼吸，"
            "允许自己只是躺着休息，睡不着也不算失败。",
            False,
        )
    if "考试" in text or "期末" in text or "考研" in text:
        return (
            "听起来是“事情太多”叠加“怕做不好”。先写下最小的一件：十分钟能开始的那种，"
            "做完再决定下一步，不用一次安排全部。",
            False,
        )
    if "不知道" in text or "开始" in text:
        return (
            "那就从最小的动作开始：打开文档，只写三行；或者先整理桌面。"
            "行动会带来一点确定感，比继续想更有用。",
            False,
        )
    if "朋友" in text or "室友" in text or "家人" in text:
        return (
            "关系里的不舒服，往往不是谁对谁错，而是需要没有被说清楚。"
            "可以先写下一句你真正想表达的话，再决定要不要发出去。",
            False,
        )
    return (
        "我听见了。先把这件事放在这里，不用马上解决。"
        "此刻身体哪里最紧绷？试着让那里松一点，我们一起慢慢来。",
        False,
    )
