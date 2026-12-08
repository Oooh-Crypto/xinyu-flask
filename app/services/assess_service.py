# -*- coding: utf-8 -*-
"""测评计分引擎：总分、等级、四维度、建议与风险转介。"""
import json

from ..utils.constants import LEVELS
from ..utils.helpers import clamp


# 每个量表的分级阈值（总分区间），自编量表按占比切分
THRESHOLDS = {
    "PHQ-9": [(0, 4, "none"), (5, 9, "mild"), (10, 14, "moderate"),
              (15, 19, "moderately_severe"), (20, 27, "severe")],
    "GAD-7": [(0, 4, "none"), (5, 9, "mild"), (10, 14, "moderate"),
              (15, 21, "moderately_severe")],
}

INTROS = {
    "none": "最近两周的情绪比较平稳，继续保持现在的节奏。",
    "mild": "情绪有些低落，但仍在可自我调节的范围。",
    "moderate": "低落已经持续了一段时间，建议预约一次专业评估。",
    "moderately_severe": "这段时间的负担比较重，建议尽快和学校心理中心聊一次。",
    "severe": "这个分数提示需要尽快获得专业支持，请优先联系学校心理中心。",
}

ADVICE = {
    "none": [
        "把现在有效的节奏记下来，它是你以后可以复用的资源。",
        "每周留一次不带目的的散步，让情绪有地方落脚。",
        "如果状态突然变化，也可以随时回来做一次测评。",
    ],
    "mild": [
        "把“今天必须完成”改成“今天先做一件小事”，从最低门槛开始恢复行动感。",
        "连续三天在同一时间记录情绪，先看清规律，再谈改变。",
        "睡前 20 分钟不看屏幕，让身体先慢下来。",
    ],
    "moderate": [
        "把担心写下来，区分“能做的”和“暂时做不了的”，只处理前者。",
        "一周内安排两次和人真实的见面，不必谈情绪，只谈日常。",
        "如果两周后分数没有下降，去学校心理中心聊一次，不必等到很严重。",
    ],
    "moderately_severe": [
        "尽快预约一次专业评估，把最近两周的睡眠、食欲和精力变化记下来带去。",
        "这段时间减少需要长期专注的任务，把目标切到“今天就过完”。",
        "告诉一个可信任的人你最近的状态，不必解释得很完整。",
    ],
    "severe": [
        "请优先联系学校心理中心或专业机构，尽快安排一次面对面评估。",
        "尽量不长时间独处，把紧急联系人放在随手可以找到的地方。",
        "如果出现伤害自己的念头，立即联系身边人，或拨打 120。",
    ],
}

DIM_KEYS = ["情绪低落", "兴趣与行动", "睡眠与精力", "自我评价"]


def level_of(scale_code, score, max_score):
    buckets = THRESHOLDS.get(scale_code)
    if buckets:
        for low, high, key in buckets:
            if low <= score <= high:
                return key
        return "severe"
    ratio = float(score) / max(1, max_score)
    if ratio < 0.2:
        return "none"
    if ratio < 0.4:
        return "mild"
    if ratio < 0.6:
        return "moderate"
    if ratio < 0.8:
        return "moderately_severe"
    return "severe"


def level_info(key):
    return LEVELS.get(key, LEVELS["mild"])


def compute_record(scale, answers):
    """answers 为选项下标列表；返回总分、等级、维度百分比。"""
    total = sum(int(a or 0) for a in answers)
    level = level_of(scale.code, total, scale.max_score)
    per = max(1, scale.max_score)
    dims = []
    # 根据题目维度聚合，维度内按题目数均分
    from ..models.assessment import ScaleQuestion
    questions = scale.questions.all()
    groups = {}
    for i, q in enumerate(questions):
        groups.setdefault(q.dim or DIM_KEYS[i % 4], []).append(int(answers[i] or 0) if i < len(answers) else 0)
    for name, vals in groups.items():
        score = sum(vals)
        max_v = len(vals) * 3
        dims.append({"name": name, "value": int(clamp(round(score * 100.0 / max_v), 8, 96))})
    if not dims:
        for i, name in enumerate(DIM_KEYS):
            dims.append({"name": name, "value": int(clamp(20 + total * 2.4, 10, 96))})
    return {
        "total": total,
        "level": level,
        "dims": dims,
        "intro": INTROS[level],
        "advice": ADVICE[level],
        "referral": level in ("moderate", "moderately_severe", "severe"),
        "answers_json": json.dumps(answers),
        "dims_json": json.dumps(dims, ensure_ascii=False),
        "percent": int(round(total * 100.0 / per)),
    }


def record_age_label(records_for_same_scale, record):
    """第 N 次测评。"""
    earlier = [r for r in records_for_same_scale if r.created_at <= record.created_at]
    return len(earlier)
