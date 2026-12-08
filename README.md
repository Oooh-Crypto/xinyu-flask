# 心屿 · 心理疗愈平台（Flask 版）

按思维导图实现的轻量 Web 项目：情绪打卡、心情日记、心理测评、疗愈内容、AI 陪伴、树洞社区、数据看板与后台管理。前端沿用上传原型稿的设计语言（暖米纸感 + 苔藓绿 + 陶土色），拆分为 Jinja2 模板与独立 CSS。

**技术栈**：Flask 2.0.3 · Flask-SQLAlchemy 2.5.1 · Flask-WTF 1.2.1 · MySQL 8 / PyMySQL（Navicat 管理）· Jinja2 3.0.3

## 需求分析

### 1. 选题背景与价值

大学生与初入职场人群的情绪问题高发，但真正走进心理咨询室的比例很低：一方面是病耻感与"我还没严重到那一步"的自我否定，另一方面是校园心理咨询资源排期长、深夜与假期不可达。

本项目定位为**低门槛的日常情绪自助工具**，不替代专业诊疗，承担三件事：

1. **看见**：用一次 30 秒的情绪打卡把"说不清的低落"变成可记录、可回看的数据；
2. **自助**：提供循证的轻量方法（呼吸放松、身体扫描、情绪命名、行为激活）与可循环聆听的环境音；
3. **兜底**：用标准化量表做初步筛查，识别危机表述并给出转介提示，把高风险用户导向线下资源。

时代意义在于：心理服务正从"治病"走向"日常维护"，这类工具填补了"没到就医程度但确实需要支持"的空白区间。

### 2. 目标用户与典型场景

| 用户角色 | 特征 | 核心诉求 | 典型场景 |
| --- | --- | --- | --- |
| 在校大学生（主要） | 18–24 岁，课业/人际/升学压力集中，作息不规律 | 快速记录情绪、睡前放松、不想被人知道 | 期末周凌晨失眠，打开"睡眠助眠"听 10 分钟雨声再记一句日记 |
| 初入职场新人 | 22–28 岁，独居、社交圈收缩 | 有人回应、被理解，但不愿向同事暴露 | 加班回家情绪低落，在树洞里匿名说一句"今天真的很累" |
| 自我觉察型用户 | 关注心理健康，习惯记录 | 长期趋势、可量化的自我认知 | 每周日看数据看板，回看情绪曲线与连续记录天数 |

### 3. 功能需求

| 编号 | 模块 | 需求描述 | 对应实现 |
| --- | --- | --- | --- |
| F1 | 账号 | 注册、登录、退出、修改密码、找回密码占位 | `views/auth.py` |
| F2 | 情绪打卡 | 1–5 分情绪 + 情绪标签 + 睡眠时长，每日一次，附对应自助建议 | `views/mood.py` |
| F3 | 心情日记 | 新增、查看、软删除进回收站、恢复、按标签筛选 | `views/diary.py` |
| F4 | 心理测评 | 量表列表、逐题作答、自动计分分级、结果页与历史记录 | `views/assessment.py`、`services/assess_service.py` |
| F5 | 疗愈内容 | 六大分类筛选、音频在线播放、收藏、播放计数 | `views/healing.py` |
| F6 | AI 陪伴 | 规则式共情回应、危机词识别与转介、会话清空、频率限制 | `views/companion.py`、`services/chat_service.py` |
| F7 | 树洞社区 | 匿名发帖、点赞、举报、高风险帖自动进待审队列 | `views/community.py`、`services/moderation_service.py` |
| F8 | 数据看板 | 14 天情绪趋势、情绪日历、累计/连续/平均统计、个性化推荐 | `views/stats.py`、`services/stats_service.py` |
| F9 | 个人中心 | 资料与偏好设置、数据导出、隐私说明 | `views/main.py` |
| F10 | 后台管理 | 数据概览、待审帖审核、内容新增/编辑/删除/上下架 | `views/admin.py` |

### 4. 非功能需求

- **隐私**：树洞匿名化（花名 + 随机头像），后台不提供用户原文的随意查看入口；
- **安全**：全站 CSRF 校验、密码哈希存储、路由级登录/管理员鉴权、AI 对话频率限制；
- **可用性**：核心页面在 1366×768 与移动端窄屏下均可正常使用，操作有 toast 即时反馈；
- **性能**：单页查询控制在毫秒级，图片与音频走静态资源，列表分页/限量加载；
- **合规**：量表结果附免责声明，明确"不构成诊断"，危机表述只做提示与转介。

### 5. 边界与不做的事

不做在线问诊、不做药物建议、不做用户间私信、不做付费内容；量表采用公开的简化版本，仅用于自我觉察。

---

## 界面预览

| 首页 | 情绪打卡 | 测评报告 |
| --- | --- | --- |
| ![首页](docs/screenshots/home.png) | ![打卡](docs/screenshots/checkin.png) | ![报告](docs/screenshots/result.png) |

---

## 目录结构

```
xinyu/
├── run.py                     # 启动入口
├── config.py                  # 开发 / 测试 / 生产配置，读取 .env
├── requirements.txt           # 依赖（对齐 flask_py38 已有版本）
├── .env.example               # 环境变量模板
├── init_db.py                 # 建表 + 演示数据
├── xinyu.sql                  # MySQL 建库建表 + 演示数据（Navicat 直接运行）
├── migrations/                # 目录占位，说明见 migrations/README.md
├── scripts/dump_mysql.py      # 把当前库导出为 xinyu.sql
├── docs/prototype.html        # 你上传的原型稿，保留作视觉对照
│
├── app/
│   ├── __init__.py            # create_app()：扩展、蓝图、错误页、CLI
│   ├── extensions.py          # db / csrf / cors
│   ├── seed.py                # 演示数据
│   │
│   ├── models/                # 数据模型
│   │   ├── user.py            # 用户
│   │   ├── mood.py            # 情绪打卡
│   │   ├── diary.py           # 心情日记
│   │   ├── assessment.py      # 量表 / 题目 / 测评记录
│   │   ├── content.py         # 疗愈内容 / 收藏
│   │   └── community.py       # 树洞 / 评论 / 点赞 / AI 消息
│   │
│   ├── services/              # 业务逻辑
│   │   ├── stats_service.py      # 连续天数、周均、7/14 天走势、情绪日历
│   │   ├── assess_service.py      # 计分引擎、分级、维度、建议、转介
│   │   ├── recommend_service.py  # 按情绪匹配内容、收藏读写
│   │   ├── chat_service.py       # AI 回复规则 + 危机表述识别
│   │   └── moderation_service.py # 树洞风险词与审核状态
│   │
│   ├── views/                 # 蓝图（按模块拆分的路由层）
│   │   ├── auth.py            # 注册 / 登录 / 退出 / 重置密码 / 改密
│   │   ├── main.py            # 首页 / 关于 / 个人中心 / 数据导出
│   │   ├── mood.py            # 情绪打卡
│   │   ├── diary.py           # 日记 + 回收站
│   │   ├── assessment.py      # 量表中心 / 答题 / 报告
│   │   ├── healing.py         # 内容库 / 收藏 / 播放计数
│   │   ├── companion.py       # AI 陪伴（含频次限制）
│   │   ├── community.py       # 树洞发布 / 点赞 / 举报
│   │   ├── stats.py           # 数据看板
│   │   └── admin.py           # 后台概览 / 审核 / 内容增删改查
│   │
│   ├── templates/
│   │   ├── base.html          # 顶部导航 + 页脚 + 播放条 + 移动端标签栏
│   │   ├── auth/              # login / register / reset_password
│   │   ├── main/              # index / about / profile
│   │   ├── mood/checkin.html
│   │   ├── diary/             # index / trash
│   │   ├── assessment/        # index / quiz / result
│   │   ├── healing/index.html
│   │   ├── companion/index.html
│   │   ├── community/treehole.html
│   │   ├── stats/dashboard.html
│   │   ├── admin/dashboard.html
│   │   ├── admin/content_form.html
│   │   └── errors/            # 404 / 500
│   │
│   ├── static/
│   │   ├── css/main.css       # 原型全部视觉规范
│   │   ├── css/pages.css      # 登录页、日历、表单等补充样式
│   │   ├── js/app.js          # toast、CSRF fetch、播放器、开关
│   │   ├── js/mood.js         # 情绪选择与提交校验
│   │   ├── js/diary.js        # 字数统计与标签
│   │   ├── js/quiz.js         # 逐题作答与提交
│   │   ├── js/chat.js         # 对话、打字效果、清空
│   │   ├── js/treehole.js     # 点赞 / 举报
│   │   ├── js/healing.js      # 播放条 / 收藏
│   │   ├── img/               # 预留（bg / items / pets 占位）
│   │   └── fonts/
│   │
│   └── utils/
│       ├── decorators.py      # login_required / admin_required / rate_limited
│       ├── helpers.py         # 日期、时间显示、情绪取值、标签拆分
│       └── constants.py       # 情绪分值、情绪类型、分类、风险词
│
└── tests/                     # 标准库 unittest，15 个用例
    ├── conftest.py
    ├── test_auth.py
    ├── test_mood.py
    ├── test_assess.py
    └── test_diary.py
```

## 与你给的目录清单的对应关系

你贴的骨架是 `studypet/`（学习宠物养成），和图片里的「心屿」功能并不对应（宠物、任务、道具、商店在心屿里没有落点）。我保留了同样的分层方式与工程约俗，把模块换成了心屿真实需要的功能：

| 原骨架 | 本项目 |
| --- | --- |
| `models/pet.py`、`task.py`、`item.py`、`record.py`、`social.py` | `mood.py`、`diary.py`、`assessment.py`、`content.py`、`community.py` |
| `services/exp/pet/task/shop/ranking` | `stats_service`、`assess_service`、`recommend_service`、`chat_service`、`moderation_service` |
| `templates/pet/ task/ shop/ stats/` | `mood/ diary/ assessment/ healing/ companion/ community/ stats/` |
| `static/css/pet.css`、`js/pet_interact.js` 等 | `pages.css`、`mood.js`、`diary.js`、`quiz.js`、`chat.js`、`treehole.js` |
| `studypet.sql` | `xinyu.sql` |
| 未给出路由层 | 新增 `app/views/`（蓝图），这是 Flask 应用工厂结构必需的 |

如果你其实想要的是「学习宠物」那一套（宠物进化、任务、道具、排行榜），告诉我，我可以按同一套分层再生成一版。

## 快速开始（Windows + conda `flask_py38`）

```cmd
conda activate flask_py38
cd xinyu
pip install -r requirements.txt
copy .env.example .env
```

依赖版本已对齐 `flask_py38`：Flask 2.0.3、Flask-SQLAlchemy 2.5.1、Flask-WTF 1.2.1、WTForms 3.1.2、Flask-Cors 3.0.10、PyMySQL 1.0.2；Jinja2 3.0.3 / Werkzeug 2.0.3 / SQLAlchemy 1.4.46 环境里已有，不需要再装。

### 方案 A：MySQL（推荐，配合 Navicat）

1. Navicat 连接本机 MySQL，新建数据库 `xinyu`，字符集 `utf8mb4`；
2. 打开并运行项目根目录的 `xinyu.sql`（会自动建表并写入演示数据）；
3. 修改 `.env` 里的 `DATABASE_URL`：
   ```
   DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/xinyu?charset=utf8mb4
   ```
4. 启动：
   ```cmd
   python run.py
   ```
5. 浏览器打开 http://127.0.0.1:5000

### 方案 B：先用 SQLite 看效果

```cmd
set USE_SQLITE=1
python init_db.py
python run.py
```

（`run.py` 首次启动会自动建表；若库里还没有任何用户，会自动写入演示数据，所以直接 `python run.py` 也能跑起来。）

### 演示账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 普通用户 | `demo` | `demo1234` |
| 管理员 | `admin` | `admin1234` |

管理员登录后，页脚会出现「后台管理」入口：`/admin/`。

## 功能与路由对照

| 思维导图一级功能 | 路由 | 已实现 |
| --- | --- | --- |
| 账户与认证 | `/auth/login`、`/auth/register`、`/auth/reset-password` | 注册校验、密码哈希、session 登录、改密、CSRF |
| 首页仪表盘 | `/` | 今日概览、连续天数、周均、睡眠、7 天走势、按情绪推荐 |
| 情绪打卡 | `/mood/checkin` | 5 档分值、8 类情绪、标签、睡眠、当天可修改、建议卡 |
| 心情日记 | `/diary/`、`/diary/trash` | 标题检索、标签、置顶、软删除、30 天回收站 |
| 心理测评 | `/assessment/`、`/assessment/<code>/quiz`、`/assessment/result/<id>` | 3 个量表、9/7 题流程、计分分级、四维度、建议、转介 |
| 疗愈内容 | `/healing/` | 六大分类筛选、播放条、收藏、播放计数 |
| AI 陪伴 | `/companion/` | 规则回复、危机表述转向、每小时 20 条上限、按用户隔离 |
| 树洞社区 | `/community/` | 花名发布、风险词转待审、点赞、举报三次下线、公约 |
| 数据看板 | `/stats/` | 14 天走势、情绪日历、累计/连续/平均 |
| 后台管理 | `/admin/` | 活跃/打卡率/待审/风险统计、审核、内容新增/编辑/删除/上下架 |
| 数据层 MySQL | `xinyu.sql` | 12 张表，Navicat 可直接查询 |

## 数据库表

`users`、`checkins`、`diaries`、`scales`、`scale_questions`、`scale_records`、`contents`、`favorites`、`posts`、`post_comments`、`post_likes`、`chat_messages`。

- 打卡：`(user_id, checkin_date)` 唯一，一天一条，可更新；
- 日记：`deleted_at` 软删除，回收站保留 30 天；
- 收藏 / 点赞：复合唯一约束，重复点击只切换状态；
- 树洞：命中风险词进入 `pending`，仅作者与管理员可见。

## 测试

```cmd
python -m unittest discover -s tests -v
```

覆盖注册登录、错误密码、权限跳转、打卡写入与更新、连续天数、量表分级、答题入库、日记软删除与恢复，共 15 个用例。

## 两个取舍说明

1. **没有 Flask-Login / Flask-Migrate / Flask-Caching**：`flask_py38` 里没有这三个包，为了不复用一套新的依赖，登录态用 Flask session + 自建装饰器，建表用 `xinyu.sql` / `flask init-db`，缓存暂不启用。以后要补迁移，见 `migrations/README.md`。
2. **AI 陪伴不接大模型**：先用规则把「倾听 + 安全边界 + 频次控制 + 隔离存储」跑通；把 `app/services/chat_service.py` 的 `reply()` 换成真实模型调用即可，路由和数据结构不用动。

## 安全与边界

- 所有表单启用 CSRF，密码使用 Werkzeug 哈希，不在页面硬编码心理援助热线；
- 测评结果明确标注「筛查不等于诊断」；中重度及以上自动展示转介卡；
- AI 与树洞命中危机表述时转向现实支持（身边人 / 学校心理中心 / 120）；
- 后台查看用户原文的描述保留为「需工单与审计」，演示版未实现审计日志。
