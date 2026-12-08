-- 心屿 · 心理疗愈平台 MySQL 初始化脚本
-- 用法：Navicat 连接 MySQL → 新建数据库 xinyu（utf8mb4）→ 运行本文件

CREATE DATABASE IF NOT EXISTS `xinyu` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `xinyu`;

DROP TABLE IF EXISTS `post_likes`;
DROP TABLE IF EXISTS `post_comments`;
DROP TABLE IF EXISTS `scale_records`;
DROP TABLE IF EXISTS `scale_questions`;
DROP TABLE IF EXISTS `posts`;
DROP TABLE IF EXISTS `favorites`;
DROP TABLE IF EXISTS `diaries`;
DROP TABLE IF EXISTS `checkins`;
DROP TABLE IF EXISTS `chat_messages`;
DROP TABLE IF EXISTS `users`;
DROP TABLE IF EXISTS `scales`;
DROP TABLE IF EXISTS `contents`;

CREATE TABLE contents (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	title VARCHAR(120) NOT NULL, 
	category VARCHAR(24) NOT NULL, 
	duration_min INTEGER, 
	cover_class VARCHAR(8), 
	description VARCHAR(255), 
	media_url VARCHAR(255), 
	status VARCHAR(16), 
	play_count INTEGER, 
	created_at DATETIME, 
	PRIMARY KEY (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE scales (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(24) NOT NULL, 
	name VARCHAR(64) NOT NULL, 
	tagline VARCHAR(32), 
	description VARCHAR(255), 
	question_count INTEGER, 
	max_score INTEGER, 
	is_custom BOOL, 
	is_active BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (code)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	username VARCHAR(32) NOT NULL, 
	nickname VARCHAR(32) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	avatar_char VARCHAR(2), 
	`role` VARCHAR(16) NOT NULL, 
	is_active BOOL, 
	daily_reminder BOOL, 
	show_alias BOOL, 
	treehole_alias VARCHAR(16), 
	created_at DATETIME, 
	last_login_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (email)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE chat_messages (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	`role` VARCHAR(8), 
	content TEXT NOT NULL, 
	risk_flag BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_chat_messages_created_at` ON `chat_messages` (`created_at`);
CREATE INDEX `ix_chat_messages_user_id` ON `chat_messages` (`user_id`);

CREATE TABLE checkins (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	checkin_date DATE NOT NULL, 
	mood_score SMALLINT NOT NULL, 
	emotion VARCHAR(16) NOT NULL, 
	tags VARCHAR(120), 
	note VARCHAR(500), 
	sleep_hours FLOAT, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_checkin_user_date UNIQUE (user_id, checkin_date), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_checkins_checkin_date` ON `checkins` (`checkin_date`);
CREATE INDEX `ix_checkins_user_id` ON `checkins` (`user_id`);

CREATE TABLE diaries (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	title VARCHAR(120) NOT NULL, 
	content TEXT NOT NULL, 
	tags VARCHAR(120), 
	is_pinned BOOL, 
	is_private BOOL, 
	deleted_at DATETIME, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_diaries_created_at` ON `diaries` (`created_at`);
CREATE INDEX `ix_diaries_deleted_at` ON `diaries` (`deleted_at`);
CREATE INDEX `ix_diaries_user_id` ON `diaries` (`user_id`);

CREATE TABLE favorites (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	content_id INTEGER NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_favorite UNIQUE (user_id, content_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(content_id) REFERENCES contents (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_favorites_content_id` ON `favorites` (`content_id`);
CREATE INDEX `ix_favorites_user_id` ON `favorites` (`user_id`);

CREATE TABLE posts (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER, 
	alias VARCHAR(16), 
	avatar_key VARCHAR(8), 
	title VARCHAR(120), 
	content TEXT NOT NULL, 
	tags VARCHAR(120), 
	like_count INTEGER, 
	report_count INTEGER, 
	status VARCHAR(16), 
	risk_hit VARCHAR(64), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_posts_created_at` ON `posts` (`created_at`);
CREATE INDEX `ix_posts_user_id` ON `posts` (`user_id`);

CREATE TABLE scale_questions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	scale_id INTEGER NOT NULL, 
	order_no INTEGER NOT NULL, 
	text VARCHAR(255) NOT NULL, 
	dim VARCHAR(24), 
	options VARCHAR(255), 
	PRIMARY KEY (id), 
	FOREIGN KEY(scale_id) REFERENCES scales (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_scale_questions_scale_id` ON `scale_questions` (`scale_id`);

CREATE TABLE scale_records (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	scale_id INTEGER NOT NULL, 
	answers TEXT, 
	total_score INTEGER, 
	level VARCHAR(24), 
	dims TEXT, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(scale_id) REFERENCES scales (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_scale_records_created_at` ON `scale_records` (`created_at`);
CREATE INDEX `ix_scale_records_scale_id` ON `scale_records` (`scale_id`);
CREATE INDEX `ix_scale_records_user_id` ON `scale_records` (`user_id`);

CREATE TABLE post_comments (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	post_id INTEGER NOT NULL, 
	alias VARCHAR(16), 
	content VARCHAR(500) NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_post_comments_post_id` ON `post_comments` (`post_id`);

CREATE TABLE post_likes (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	post_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_post_like UNIQUE (post_id, user_id), 
	FOREIGN KEY(post_id) REFERENCES posts (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)CHARSET=utf8mb4 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX `ix_post_likes_post_id` ON `post_likes` (`post_id`);
CREATE INDEX `ix_post_likes_user_id` ON `post_likes` (`user_id`);

-- contents
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (1, '4-7-8 呼吸练习', '呼吸放松', 6, 'c1', '给过快的思绪降一点速。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (2, '睡前身体扫描', '正念冥想', 12, 'c2', '从脚趾到眉心，一处一处松开。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (3, '雨落竹林', '自然声音', 30, 'c3', '适合阅读与入睡时的背景声。', '', 'pending', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (4, '焦虑不是敌人', '情绪科普', 5, 'c4', '理解身体发出的提醒。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (5, '写给夜里的自己', '用户故事', 8, 'c5', '一位读者授权的夜间手记。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (6, '晨间唤醒', '呼吸放松', 10, 'c6', '在开始一天之前，先站稳。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (7, '把担心写下来', '情绪科普', 7, 'c1', '担忧外化练习，给情绪一个出口。', '', 'published', 0, '2026-12-06 02:27:41');
INSERT INTO `contents` (`id`, `title`, `category`, `duration_min`, `cover_class`, `description`, `media_url`, `status`, `play_count`, `created_at`) VALUES (8, '雨后的操场', '自然声音', 25, 'c2', '傍晚的蝉鸣与远处的球声。', '', 'published', 0, '2026-12-06 02:27:41');

-- scales
INSERT INTO `scales` (`id`, `code`, `name`, `tagline`, `description`, `question_count`, `max_score`, `is_custom`, `is_active`, `created_at`) VALUES (1, 'PHQ-9', 'PHQ-9 情绪自评', '情绪筛查', '回顾最近两周的情绪、睡眠与精力状态，含一条危机条目。', 9, 27, 0, 1, '2026-12-06 02:27:41');
INSERT INTO `scales` (`id`, `code`, `name`, `tagline`, `description`, `question_count`, `max_score`, `is_custom`, `is_active`, `created_at`) VALUES (2, 'GAD-7', 'GAD-7 焦虑自评', '焦虑筛查', '了解近两周的担忧频率与身体紧张程度。', 7, 21, 0, 1, '2026-12-06 02:27:41');
INSERT INTO `scales` (`id`, `code`, `name`, `tagline`, `description`, `question_count`, `max_score`, `is_custom`, `is_active`, `created_at`) VALUES (3, 'MOOD-8', '情绪状态自评', '自编量表', '从情绪稳定、压力感受、社会支持、意义感四个维度观察自己。', 8, 24, 1, 1, '2026-12-06 02:27:41');

-- users
INSERT INTO `users` (`id`, `username`, `nickname`, `email`, `password_hash`, `avatar_char`, `role`, `is_active`, `daily_reminder`, `show_alias`, `treehole_alias`, `created_at`, `last_login_at`) VALUES (1, 'demo', '林间的风', 'demo@xinyu.local', 'pbkdf2:sha256:260000$zh4WmYCbKpN5MWS7$f1d34603ce27a5200d1a0ac2c25e0fd181959728ff6e6816f6c9b252101e0fe2', '风', 'user', 1, 1, 1, '松针', '2026-09-17 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `users` (`id`, `username`, `nickname`, `email`, `password_hash`, `avatar_char`, `role`, `is_active`, `daily_reminder`, `show_alias`, `treehole_alias`, `created_at`, `last_login_at`) VALUES (2, 'admin', '心屿管理员', 'admin@xinyu.local', 'pbkdf2:sha256:260000$C4X5DUthrrxAza9Z$9edc771792a6e1978a101843ea2045c927c9c1d5a0f6167637090f89e5463c77', '屿', 'admin', 1, 1, 1, '守林人', '2026-12-06 02:27:41', NULL);

-- chat_messages
INSERT INTO `chat_messages` (`id`, `user_id`, `role`, `content`, `risk_flag`, `created_at`) VALUES (1, 1, 'bot', '晚上好。今天有什么想说的，都可以放在这里。不用组织语言，慢慢来。', 0, '2026-12-06 02:07:41');
INSERT INTO `chat_messages` (`id`, `user_id`, `role`, `content`, `risk_flag`, `created_at`) VALUES (2, 1, 'user', '快期末了，明明有很多事，却一直提不起劲，越拖越焦虑。', 0, '2026-12-06 02:09:41');
INSERT INTO `chat_messages` (`id`, `user_id`, `role`, `content`, `risk_flag`, `created_at`) VALUES (3, 1, 'bot', '听起来不是懒，而是被“必须做好”的重量压住了。先不急着安排全部任务，能不能挑一件十分钟内能开始的小事？', 0, '2026-12-06 02:10:41');

-- checkins
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (1, 1, '2026-12-06', 4, '平静', '', '傍晚的风把脑子吹空了一点。', 7.2, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (2, 1, '2026-12-05', 4, '平静', '', '普通的一天，也算过得去。', 7.4, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (3, 1, '2026-12-04', 5, '愉快', '', '和朋友一起吃了饭，很好。', 8.1, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (4, 1, '2026-12-03', 3, '一般', '', '有点困，晚上早点睡。', 6.5, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (5, 1, '2026-12-02', 4, '疲惫', '', '事情有点多，先把最小的一件做完了。', 7.6, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (6, 1, '2026-12-01', 4, '愉悦', '', '早上晒到了太阳，心情比昨天轻一点。', 6.8, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (7, 1, '2026-11-30', 3, '平静', '', '今天没有完成计划，但在楼下走了二十分钟。', 7.2, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (8, 1, '2026-11-29', 3, '平静', '', '', 7.0, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (9, 1, '2026-11-28', 4, '平静', '', '', 7.0, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (10, 1, '2026-11-27', 3, '平静', '', '', 7.0, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (11, 1, '2026-11-26', 3, '平静', '', '', 7.0, '2026-12-06 02:27:41', '2026-12-06 02:27:41');
INSERT INTO `checkins` (`id`, `user_id`, `checkin_date`, `mood_score`, `emotion`, `tags`, `note`, `sleep_hours`, `created_at`, `updated_at`) VALUES (12, 1, '2026-11-25', 4, '平静', '', '', 7.0, '2026-12-06 02:27:41', '2026-12-06 02:27:41');

-- diaries
INSERT INTO `diaries` (`id`, `user_id`, `title`, `content`, `tags`, `is_pinned`, `is_private`, `deleted_at`, `created_at`) VALUES (1, 1, '傍晚的风把脑子吹空了一点', '今天没有完成计划，但在楼下走了二十分钟，看到了很好的天色。', '日常,自我觉察', 1, 1, NULL, '2026-12-05 00:27:41');
INSERT INTO `diaries` (`id`, `user_id`, `title`, `content`, `tags`, `is_pinned`, `is_private`, `deleted_at`, `created_at`) VALUES (2, 1, '和妈妈通了一个电话', '没有聊成绩，只是说了天气和午饭。挂掉之后心里松了一点。', '人际', 0, 1, NULL, '2026-12-02 23:27:41');
INSERT INTO `diaries` (`id`, `user_id`, `title`, `content`, `tags`, `is_pinned`, `is_private`, `deleted_at`, `created_at`) VALUES (3, 1, '关于期末的担心', '把担心写下来之后，发现真正害怕的是“让别人失望”，而不是考试本身。', '学业,自我觉察', 0, 1, NULL, '2026-12-01 01:27:41');

-- posts
INSERT INTO `posts` (`id`, `user_id`, `alias`, `avatar_key`, `title`, `content`, `tags`, `like_count`, `report_count`, `status`, `risk_hit`, `created_at`) VALUES (1, 1, '松针', 'a1', '期末周，好像只剩下熬', '连续三天两点睡，白天像在水里走路。知道该调整，但停下来又会更慌。', '# 期末,# 睡不着', 23, 0, 'published', '', '2026-12-06 02:15:41');
INSERT INTO `posts` (`id`, `user_id`, `alias`, `avatar_key`, `title`, `content`, `tags`, `like_count`, `report_count`, `status`, `risk_hit`, `created_at`) VALUES (2, 1, '晚风', 'a2', '和室友冷战了三天', '其实不是大事，就是谁都不肯先开口。房间很安静，安静得有点难受。', '# 人际,# 想说说话', 41, 0, 'published', '', '2026-12-06 01:27:41');
INSERT INTO `posts` (`id`, `user_id`, `alias`, `avatar_key`, `title`, `content`, `tags`, `like_count`, `report_count`, `status`, `risk_hit`, `created_at`) VALUES (3, 1, '苔藓', 'a3', '今天有认真吃饭', '一个人去吃了热汤面，加了两个蛋。算是今天做得不错的一件事。', '# 日常', 67, 0, 'published', '', '2026-12-05 21:27:41');
INSERT INTO `posts` (`id`, `user_id`, `alias`, `avatar_key`, `title`, `content`, `tags`, `like_count`, `report_count`, `status`, `risk_hit`, `created_at`) VALUES (4, 1, '苔藓', 'a3', '最近真的撑不下去了', '最近真的撑不下去了，不想活，也不知道该跟谁说。', '# 想说说话', 0, 0, 'pending', '不想活', '2026-12-05 18:27:41');

-- scale_questions
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (1, 1, 0, '做事时提不起劲，或没有兴趣。', '兴趣与行动', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (2, 1, 1, '感到心情低落、沮丧或绝望。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (3, 1, 2, '入睡困难、睡不安稳，或睡得太多。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (4, 1, 3, '感到疲倦，或没有力气。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (5, 1, 4, '食欲不振，或吃得太多。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (6, 1, 5, '觉得自己很糟，或让家人失望。', '自我评价', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (7, 1, 6, '难以集中注意力，比如看书或听课时。', '兴趣与行动', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (8, 1, 7, '动作或说话慢到别人都察觉，或相反地烦躁不安。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (9, 1, 8, '有不如死掉，或伤害自己的念头。', '自我评价', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (10, 2, 0, '感到紧张、焦虑或烦躁。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (11, 2, 1, '无法停止或控制担忧。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (12, 2, 2, '对各种各样的事情担忧过多。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (13, 2, 3, '很难放松下来。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (14, 2, 4, '由于不安而无法静坐。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (15, 2, 5, '容易烦恼或变得易怒。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (16, 2, 6, '感到害怕，好像会发生可怕的事情。', '睡眠与精力', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (17, 3, 0, '最近两周，我的情绪大体是稳定的。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (18, 3, 1, '我能觉察到自己的情绪变化。', '情绪低落', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (19, 3, 2, '压力来的时候，我知道可以先做什么。', '压力感受', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (20, 3, 3, '我能给自己留出恢复的时间。', '压力感受', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (21, 3, 4, '遇到困难时，我至少有一个可以联系的人。', '社会支持', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (22, 3, 5, '我愿意让别人知道我的真实状态。', '社会支持', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (23, 3, 6, '我觉得日常里还有让我期待的小事。', '意义感', '完全不会,有几天,一半以上的日子,几乎每天');
INSERT INTO `scale_questions` (`id`, `scale_id`, `order_no`, `text`, `dim`, `options`) VALUES (24, 3, 7, '我做的事情和我在意的价值是接近的。', '意义感', '完全不会,有几天,一半以上的日子,几乎每天');

-- scale_records
INSERT INTO `scale_records` (`id`, `user_id`, `scale_id`, `answers`, `total_score`, `level`, `dims`, `created_at`) VALUES (1, 1, 1, '[2, 2, 1, 2, 1, 2, 1, 2, 2]', 15, 'moderately_severe', '[{"name": "兴趣与行动", "value": 50}, {"name": "情绪低落", "value": 67}, {"name": "睡眠与精力", "value": 50}, {"name": "自我评价", "value": 67}]', '2026-10-18 02:27:41');
INSERT INTO `scale_records` (`id`, `user_id`, `scale_id`, `answers`, `total_score`, `level`, `dims`, `created_at`) VALUES (2, 1, 1, '[2, 1, 1, 2, 1, 1, 1, 1, 1]', 11, 'moderate', '[{"name": "兴趣与行动", "value": 50}, {"name": "情绪低落", "value": 33}, {"name": "睡眠与精力", "value": 42}, {"name": "自我评价", "value": 33}]', '2026-11-22 02:27:41');
INSERT INTO `scale_records` (`id`, `user_id`, `scale_id`, `answers`, `total_score`, `level`, `dims`, `created_at`) VALUES (3, 1, 2, '[1, 1, 0, 1, 1, 1, 1]', 6, 'mild', '[{"name": "情绪低落", "value": 25}, {"name": "睡眠与精力", "value": 33}]', '2026-11-22 02:27:41');

-- post_comments
INSERT INTO `post_comments` (`id`, `post_id`, `alias`, `content`, `created_at`) VALUES (1, 1, '晚风', '我也有过，先把睡觉当成任务完成。', '2026-12-06 02:27:41');

-- 成长任务：微行动模板与每日完成记录
CREATE TABLE IF NOT EXISTS `task_templates` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(24) NOT NULL,
  `title` varchar(64) NOT NULL,
  `detail` varchar(200) DEFAULT NULL,
  `category` varchar(16) NOT NULL DEFAULT '觉察',
  `minutes` int DEFAULT '5',
  `points` int DEFAULT '2',
  `is_active` tinyint(1) DEFAULT '1',
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `task_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `template_id` int NOT NULL,
  `log_date` date NOT NULL,
  `done` tinyint(1) DEFAULT '0',
  `done_at` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_task_user_tpl_date` (`user_id`,`template_id`,`log_date`),
  KEY `ix_task_logs_log_date` (`log_date`),
  KEY `ix_task_logs_user_id` (`user_id`),
  CONSTRAINT `task_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `task_logs_ibfk_2` FOREIGN KEY (`template_id`) REFERENCES `task_templates` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `task_templates` (`id`, `code`, `title`, `detail`, `category`, `minutes`, `points`) VALUES
(1, 'T-WATER', '喝一杯温水', '起身倒一杯水，慢慢喝完，顺便看看窗外。', '身体', 3, 2),
(2, 'T-WALK', '出门走 5 分钟', '不设目的地，走到楼下再回来也算。', '身体', 5, 3),
(3, 'T-STRETCH', '伸展一下肩颈', '双手上举、侧弯各三次，让肩颈松一点。', '身体', 4, 2),
(4, 'T-SLEEP', '提前 20 分钟放下手机', '给入睡留一点缓冲，不必立刻睡着。', '身体', 5, 3),
(5, 'T-TIDY', '收拾桌面的一角', '只收拾一角就好，不需要整理整个房间。', '秩序', 5, 2),
(6, 'T-PLAN', '写下明天最重要的一件事', '只写一件，写得越具体越好。', '秩序', 4, 2),
(7, 'T-NAME', '给此刻的情绪命个名', '是烦躁、失落还是疲惫？写下来就算完成。', '觉察', 3, 2),
(8, 'T-BREATH', '做三轮缓慢呼吸', '吸气四拍、呼气六拍，三轮就够。', '觉察', 3, 2),
(9, 'T-GRATE', '记一件今天还不错的小事', '一顿热饭、一阵风都可以，一句话即可。', '觉察', 4, 2),
(10, 'T-CALL', '给一个信任的人发消息', '不用谈心，问一句“吃了吗”也算联结。', '联结', 5, 3),
(11, 'T-HELP', '帮别人一个小忙', '顺手带个快递、让个座，都算。', '联结', 6, 3),
(12, 'T-SELF', '对自己说一句公道话', '把“我真差”换成“我今天已经撑住了一部分”。', '联结', 3, 2);

