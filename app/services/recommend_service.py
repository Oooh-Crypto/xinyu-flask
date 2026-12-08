# -*- coding: utf-8 -*-
"""内容推荐：按当日情绪匹配分类，不足时用高分内容补齐。"""
from ..models.content import Content, Favorite
from ..utils.constants import EMOTION_MAP


def for_emotion(emotion, limit=3):
    category = EMOTION_MAP.get(emotion or "", {}).get("category")
    picks = []
    if category:
        picks = Content.query.filter_by(status="published", category=category).limit(limit).all()
    if len(picks) < limit:
        exist_ids = [c.id for c in picks]
        more = Content.query.filter(Content.status == "published",
                                    ~Content.id.in_(exist_ids or [0])) \
            .order_by(Content.duration_min.asc()).limit(limit - len(picks)).all()
        picks.extend(more)
    return picks


def is_favorite(user_id, content_id):
    return Favorite.query.filter_by(user_id=user_id, content_id=content_id).first() is not None


def toggle_favorite(user_id, content_id):
    row = Favorite.query.filter_by(user_id=user_id, content_id=content_id).first()
    if row:
        from ..extensions import db
        db.session.delete(row)
        db.session.commit()
        return False
    from ..extensions import db
    db.session.add(Favorite(user_id=user_id, content_id=content_id))
    db.session.commit()
    return True
