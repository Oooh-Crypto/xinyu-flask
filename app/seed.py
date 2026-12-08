# -*- coding: utf-8 -*-
"""演示数据：与前端原型一致的账号、打卡、日记、量表、内容与树洞。"""
from datetime import date, datetime, timedelta

from .extensions import db
from .models.user import User
from .models.mood import Checkin
from .models.diary import Diary
from .models.assessment import Scale, ScaleQuestion, ScaleRecord
from .models.content import Content
from .models.community import Post, PostComment, ChatMessage
from .models.task import TaskTemplate
from .services import task_service
from .services.assess_service import compute_record

DEMO_USER = ("demo", "demo1234")
ADMIN_USER = ("admin", "admin1234")


def _checkin_series(uid):
    """近 14 天打卡，最后 7 天与原型的走势一致。"""
    scores = [3, 4, 4, 3, 5, 4, 4]
    emotions = ["平静", "愉悦", "疲惫", "一般", "愉快", "平静", "平静"]
    notes = [
        "今天没有完成计划，但在楼下走了二十分钟。",
        "早上晒到了太阳，心情比昨天轻一点。",
        "事情有点多，先把最小的一件做完了。",
        "有点困，晚上早点睡。",
        "和朋友一起吃了饭，很好。",
        "普通的一天，也算过得去。",
        "傍晚的风把脑子吹空了一点。",
    ]
    today = date.today()
    rows = []
    for i in range(12):
        d = today - timedelta(days=i)
        idx = (6 - i) % 7
        rows.append(Checkin(
            user_id=uid, checkin_date=d,
            mood_score=scores[idx] if i < 7 else [3, 4, 3, 4, 3][i % 5],
            emotion=(emotions[idx] if i < 7 else "平静"),
            note=notes[idx] if i < 7 else "",
            sleep_hours=[7.2, 6.8, 7.6, 6.5, 8.1, 7.4, 7.2][idx] if i < 7 else 7.0,
        ))
    return rows


def seed_all():
    """幂等：已存在 demo 用户则直接返回 0。"""
    if User.query.filter_by(username=DEMO_USER[0]).first():
        return 0

    demo = User(username="demo", nickname="林间的风", email="demo@xinyu.local",
                avatar_char="风", treehole_alias="松针",
                created_at=datetime.now() - timedelta(days=80),
                last_login_at=datetime.now())
    demo.set_password(DEMO_USER[1])
    admin = User(username="admin", nickname="心屿管理员", email="admin@xinyu.local",
                 avatar_char="屿", role="admin", treehole_alias="守林人")
    admin.set_password(ADMIN_USER[1])
    db.session.add_all([demo, admin])
    db.session.flush()

    for c in _checkin_series(demo.id):
        db.session.add(c)

    diaries = [
        Diary(user_id=demo.id, title="傍晚的风把脑子吹空了一点",
              content="今天没有完成计划，但在楼下走了二十分钟，看到了很好的天色。",
              tags="日常,自我觉察", is_pinned=True,
              created_at=datetime.now() - timedelta(days=1, hours=2)),
        Diary(user_id=demo.id, title="和妈妈通了一个电话",
              content="没有聊成绩，只是说了天气和午饭。挂掉之后心里松了一点。",
              tags="人际", created_at=datetime.now() - timedelta(days=3, hours=3)),
        Diary(user_id=demo.id, title="关于期末的担心",
              content="把担心写下来之后，发现真正害怕的是“让别人失望”，而不是考试本身。",
              tags="学业,自我觉察", created_at=datetime.now() - timedelta(days=5, hours=1)),
    ]
    db.session.add_all(diaries)

    # ---------- 量表 ----------
    phq = Scale(code="PHQ-9", name="PHQ-9 情绪自评", tagline="情绪筛查",
                description="回顾最近两周的情绪、睡眠与精力状态，含一条危机条目。",
                question_count=9, max_score=27)
    gad = Scale(code="GAD-7", name="GAD-7 焦虑自评", tagline="焦虑筛查",
                description="了解近两周的担忧频率与身体紧张程度。",
                question_count=7, max_score=21)
    custom = Scale(code="MOOD-8", name="情绪状态自评", tagline="自编量表",
                   description="从情绪稳定、压力感受、社会支持、意义感四个维度观察自己。",
                   question_count=8, max_score=24, is_custom=True)
    db.session.add_all([phq, gad, custom])
    db.session.flush()

    phq_qs = [
        ("做事时提不起劲，或没有兴趣。", "兴趣与行动"),
        ("感到心情低落、沮丧或绝望。", "情绪低落"),
        ("入睡困难、睡不安稳，或睡得太多。", "睡眠与精力"),
        ("感到疲倦，或没有力气。", "睡眠与精力"),
        ("食欲不振，或吃得太多。", "睡眠与精力"),
        ("觉得自己很糟，或让家人失望。", "自我评价"),
        ("难以集中注意力，比如看书或听课时。", "兴趣与行动"),
        ("动作或说话慢到别人都察觉，或相反地烦躁不安。", "睡眠与精力"),
        ("有不如死掉，或伤害自己的念头。", "自我评价"),
    ]
    gad_qs = [
        ("感到紧张、焦虑或烦躁。", "情绪低落"),
        ("无法停止或控制担忧。", "情绪低落"),
        ("对各种各样的事情担忧过多。", "情绪低落"),
        ("很难放松下来。", "睡眠与精力"),
        ("由于不安而无法静坐。", "睡眠与精力"),
        ("容易烦恼或变得易怒。", "情绪低落"),
        ("感到害怕，好像会发生可怕的事情。", "睡眠与精力"),
    ]
    custom_qs = [
        ("最近两周，我的情绪大体是稳定的。", "情绪低落"),
        ("我能觉察到自己的情绪变化。", "情绪低落"),
        ("压力来的时候，我知道可以先做什么。", "压力感受"),
        ("我能给自己留出恢复的时间。", "压力感受"),
        ("遇到困难时，我至少有一个可以联系的人。", "社会支持"),
        ("我愿意让别人知道我的真实状态。", "社会支持"),
        ("我觉得日常里还有让我期待的小事。", "意义感"),
        ("我做的事情和我在意的价值是接近的。", "意义感"),
    ]
    for idx, (text, dim) in enumerate(phq_qs):
        db.session.add(ScaleQuestion(scale_id=phq.id, order_no=idx, text=text, dim=dim))
    for idx, (text, dim) in enumerate(gad_qs):
        db.session.add(ScaleQuestion(scale_id=gad.id, order_no=idx, text=text, dim=dim))
    for idx, (text, dim) in enumerate(custom_qs):
        db.session.add(ScaleQuestion(scale_id=custom.id, order_no=idx, text=text, dim=dim))

    # 历史测评记录（原型中的 15 / 11 / 6 分），维度由计分引擎算好一并入库
    def history(scale, answers, days):
        result = compute_record(scale, answers)
        return ScaleRecord(
            user_id=demo.id, scale_id=scale.id,
            answers=result["answers_json"], total_score=result["total"],
            level=result["level"], dims=result["dims_json"],
            created_at=datetime.now() - timedelta(days=days),
        )

    db.session.add_all([
        history(phq, [2, 2, 1, 2, 1, 2, 1, 2, 2], 49),
        history(phq, [2, 1, 1, 2, 1, 1, 1, 1, 1], 14),
        history(gad, [1, 1, 0, 1, 1, 1, 1], 14),
    ])

    # ---------- 内容库 ----------
    contents = [
        ("4-7-8 呼吸练习", "呼吸放松", 6, "c1", "给过快的思绪降一点速。", "published"),
        ("睡前身体扫描", "正念冥想", 12, "c2", "从脚趾到眉心，一处一处松开。", "published"),
        ("雨落竹林", "自然声音", 30, "c3", "适合阅读与入睡时的背景声。", "pending"),
        ("焦虑不是敌人", "情绪科普", 5, "c4", "理解身体发出的提醒。", "published"),
        ("写给夜里的自己", "用户故事", 8, "c5", "一位读者授权的夜间手记。", "published"),
        ("晨间唤醒", "呼吸放松", 10, "c6", "在开始一天之前，先站稳。", "published"),
        ("把担心写下来", "情绪科普", 7, "c1", "担忧外化练习，给情绪一个出口。", "published"),
        ("雨后的操场", "自然声音", 25, "c2", "傍晚的蝉鸣与远处的球声。", "published"),
    ]
    for title, cat, dur, cls, desc, status in contents:
        db.session.add(Content(title=title, category=cat, duration_min=dur,
                               cover_class=cls, description=desc, status=status))

    # ---------- 树洞 ----------
    posts = [
        Post(user_id=demo.id, alias="松针", avatar_key="a1", title="期末周，好像只剩下熬",
             content="连续三天两点睡，白天像在水里走路。知道该调整，但停下来又会更慌。",
             tags="# 期末,# 睡不着", like_count=23, status="published",
             created_at=datetime.now() - timedelta(minutes=12)),
        Post(user_id=demo.id, alias="晚风", avatar_key="a2", title="和室友冷战了三天",
             content="其实不是大事，就是谁都不肯先开口。房间很安静，安静得有点难受。",
             tags="# 人际,# 想说说话", like_count=41, status="published",
             created_at=datetime.now() - timedelta(hours=1)),
        Post(user_id=demo.id, alias="苔藓", avatar_key="a3", title="今天有认真吃饭",
             content="一个人去吃了热汤面，加了两个蛋。算是今天做得不错的一件事。",
             tags="# 日常", like_count=67, status="published",
             created_at=datetime.now() - timedelta(hours=5)),
        Post(user_id=demo.id, alias="苔藓", avatar_key="a3", title="最近真的撑不下去了",
             content="最近真的撑不下去了，不想活，也不知道该跟谁说。",
             tags="# 想说说话", like_count=0, status="pending", risk_hit="不想活",
             created_at=datetime.now() - timedelta(hours=8)),
    ]
    db.session.add_all(posts)
    db.session.flush()
    db.session.add(PostComment(post_id=posts[0].id, alias="晚风",
                               content="我也有过，先把睡觉当成任务完成。"))

    db.session.add_all([
        ChatMessage(user_id=demo.id, role="bot",
                    content="晚上好。今天有什么想说的，都可以放在这里。不用组织语言，慢慢来。",
                    created_at=datetime.now() - timedelta(minutes=20)),
        ChatMessage(user_id=demo.id, role="user",
                    content="快期末了，明明有很多事，却一直提不起劲，越拖越焦虑。",
                    created_at=datetime.now() - timedelta(minutes=18)),
        ChatMessage(user_id=demo.id, role="bot",
                    content="听起来不是懒，而是被“必须做好”的重量压住了。先不急着安排全部任务，能不能挑一件十分钟内能开始的小事？",
                    created_at=datetime.now() - timedelta(minutes=17)),
    ])

    # ---------- 成长任务 ----------
    templates = [
        ("T-WATER", "喝一杯温水", "起身倒一杯水，慢慢喝完，顺便看看窗外。", "身体", 3, 2),
        ("T-WALK", "出门走 5 分钟", "不设目的地，走到楼下再回来也算。", "身体", 5, 3),
        ("T-STRETCH", "伸展一下肩颈", "双手上举、侧弯各三次，让肩颈松一点。", "身体", 4, 2),
        ("T-SLEEP", "提前 20 分钟放下手机", "给入睡留一点缓冲，不必立刻睡着。", "身体", 5, 3),
        ("T-TIDY", "收拾桌面的一角", "只收拾一角就好，不需要整理整个房间。", "秩序", 5, 2),
        ("T-PLAN", "写下明天最重要的一件事", "只写一件，写得越具体越好。", "秩序", 4, 2),
        ("T-NAME", "给此刻的情绪命个名", "是烦躁、失落还是疲惫？写下来就算完成。", "觉察", 3, 2),
        ("T-BREATH", "做三轮缓慢呼吸", "吸气四拍、呼气六拍，三轮就够。", "觉察", 3, 2),
        ("T-GRATE", "记一件今天还不错的小事", "一顿热饭、一阵风都可以，一句话即可。", "觉察", 4, 2),
        ("T-CALL", "给一个信任的人发消息", "不用谈心，问一句“吃了吗”也算联结。", "联结", 5, 3),
        ("T-HELP", "帮别人一个小忙", "顺手带个快递、让个座，都算。", "联结", 6, 3),
        ("T-SELF", "对自己说一句公道话", "把“我真差”换成“我今天已经撑住了一部分”。", "联结", 3, 2),
    ]
    for code, title, detail, cat, minutes, points in templates:
        db.session.add(TaskTemplate(code=code, title=title, detail=detail,
                                    category=cat, minutes=minutes, points=points))
    db.session.flush()
    task_service.seed_logs(demo.id, days=6)

    db.session.commit()
    return 1
