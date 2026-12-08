# -*- coding: utf-8 -*-
"""业务枚举常量：情绪分值、情绪类型、测评等级、内容分类等。"""

# 情绪分值 1-5
MOODS = [
    {"value": 1, "label": "很低落", "color": "#C9CFC0",
     "mouth": "M16 32c4-4 10-4 14 0", "tip": "先允许自己停下来，做一次缓慢呼吸"},
    {"value": 2, "label": "低落", "color": "#D3DCC6",
     "mouth": "M16 31c4-2 10-2 14 0", "tip": "行为激活：先完成一件很小的事"},
    {"value": 3, "label": "一般", "color": "#DCE7CF",
     "mouth": "M16 30c4 1 10 1 14 0", "tip": "保持现在的节奏，记录一次身体感受"},
    {"value": 4, "label": "还不错", "color": "#C3D8B4",
     "mouth": "M16 29c4 4 10 4 14 0", "tip": "把今天让你舒服的细节写下来"},
    {"value": 5, "label": "很好", "color": "#AECB9F",
     "mouth": "M16 28c4 6 10 6 14 0", "tip": "记住这一刻，它就是你的资源"},
]
MOOD_MAP = {m["value"]: m for m in MOODS}

# 主要情绪（六类 + 两类常见延伸，与思维导图“六类情绪”一致）
EMOTIONS = [
    {"name": "平静", "color": "#A8C3B0", "tip": "呼吸练习、身体扫描", "category": "正念冥想"},
    {"name": "愉悦", "color": "#E8C07D", "tip": "记录感恩、积极日记", "category": "情绪科普"},
    {"name": "期待", "color": "#A9C2DC", "tip": "目标拆解、行动清单", "category": "情绪科普"},
    {"name": "疲惫", "color": "#C9C2B4", "tip": "睡眠引导、渐进放松", "category": "睡眠助眠"},
    {"name": "焦虑", "color": "#D8B48C", "tip": "4-7-8 呼吸、担忧外化", "category": "呼吸放松"},
    {"name": "低落", "color": "#9FAECB", "tip": "行为激活、光照建议", "category": "情绪科普"},
    {"name": "愤怒", "color": "#D9A79B", "tip": "情绪命名、暂停练习", "category": "呼吸放松"},
    {"name": "孤独", "color": "#B9B3C6", "tip": "联结练习、树洞浏览", "category": "用户故事"},
]
EMOTION_MAP = {e["name"]: e for e in EMOTIONS}

# 疗愈内容分类
CONTENT_CATEGORIES = ["呼吸放松", "正念冥想", "睡眠助眠", "情绪科普", "自然声音", "用户故事"]

# 测评等级（按总分占比划分，具体阈值见 assess_service）
LEVELS = {
    "none": {"label": "无或极轻", "pill": "pill", "color": "#7C9475"},
    "mild": {"label": "轻度", "pill": "pill", "color": "#7C9475"},
    "moderate": {"label": "中度", "pill": "pill warm", "color": "#C2A377"},
    "moderately_severe": {"label": "中重度", "pill": "pill warm", "color": "#BF8A6A"},
    "severe": {"label": "重度", "pill": "pill warm", "color": "#BF8A6A"},
}

# 打卡 / 日记标签
DIARY_TAGS = ["日常", "学业", "人际", "自我觉察", "睡眠", "家庭"]
TREEHOLE_TAGS = ["# 期末", "# 睡不着", "# 想说说话", "# 人际", "# 日常"]

# 危机表述检测词（仅用于提示与转介，不做诊断）
RISK_WORDS = ["不想活", "自杀", "活不下去", "结束自己", "伤害自己", "自残", "轻生"]

# 登录后允许访问的角色
ROLE_USER = "user"
ROLE_ADMIN = "admin"
