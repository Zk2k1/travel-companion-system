-- ============================================================================
-- 结伴旅行智能匹配与协同管理系统 - 数据库建表脚本
-- 兼容版本: MySQL 5.7+ (InnoDB / utf8mb4_unicode_ci)
-- 数据库名: travel_companion
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `travel_companion`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE `travel_companion`;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------------------------------------------------------
-- 1. 用户与权限管理 (模块1)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `users` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` VARCHAR(64) NOT NULL COMMENT '用户名',
  `email` VARCHAR(128) NOT NULL COMMENT '邮箱',
  `password_hash` VARCHAR(255) NOT NULL COMMENT '密码哈希(bcrypt)',
  `nickname` VARCHAR(64) NOT NULL COMMENT '昵称',
  `avatar_url` VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
  `gender` VARCHAR(16) DEFAULT 'unknown' COMMENT '性别: male/female/unknown',
  `age` TINYINT UNSIGNED DEFAULT NULL COMMENT '年龄',
  `city` VARCHAR(64) DEFAULT NULL COMMENT '常驻城市',
  `bio` VARCHAR(500) DEFAULT NULL COMMENT '个人简介',
  `role` VARCHAR(16) NOT NULL DEFAULT 'user' COMMENT '角色: user/admin',
  `status` VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT '状态: active/banned',
  `credit_score` DECIMAL(5,2) NOT NULL DEFAULT 100.00 COMMENT '信用分(0-100)',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_users_username` (`username`),
  UNIQUE KEY `uk_users_email` (`email`),
  KEY `idx_users_role_status` (`role`, `status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ----------------------------------------------------------------------------
-- 2. 旅行偏好画像 (模块2)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user_preferences` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '关联用户ID',
  `interest_tags` JSON DEFAULT NULL COMMENT '兴趣标签数组, 如["摄影","美食","徒步"]',
  `budget_min` INT UNSIGNED NOT NULL DEFAULT 1000 COMMENT '默认预算下限(元)',
  `budget_max` INT UNSIGNED NOT NULL DEFAULT 5000 COMMENT '默认预算上限(元)',
  `travel_pace` VARCHAR(32) NOT NULL DEFAULT 'moderate' COMMENT '旅行节奏: relaxed/moderate/intensive',
  `accommodation_pref` VARCHAR(32) NOT NULL DEFAULT 'comfort' COMMENT '住宿偏好: hostel/budget/comfort/luxury',
  `transport_pref` VARCHAR(32) NOT NULL DEFAULT 'public' COMMENT '交通偏好: public/self_drive/charter/mixed',
  `diet_pref` VARCHAR(64) DEFAULT NULL COMMENT '饮食偏好或忌口',
  `wake_up_habit` VARCHAR(32) NOT NULL DEFAULT 'normal' COMMENT '作息习惯: early_bird/normal/night_owl',
  `smoking_ok` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否接受同行抽烟: 0否 1是',
  `personality_tags` JSON DEFAULT NULL COMMENT '性格标签数组, 如["随和","擅长攻略"]',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_pref_user_id` (`user_id`),
  CONSTRAINT `fk_pref_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户旅行偏好画像表';

-- ----------------------------------------------------------------------------
-- 3. 假期时间管理 (模块3)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user_vacations` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT UNSIGNED NOT NULL,
  `title` VARCHAR(100) NOT NULL COMMENT '假期名称, 如五一假期/年假',
  `start_date` DATE NOT NULL COMMENT '开始日期',
  `end_date` DATE NOT NULL COMMENT '结束日期',
  `flexibility_days` TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '前后可弹性调整天数',
  `constraint_note` VARCHAR(255) DEFAULT NULL COMMENT '时间约束说明',
  `status` VARCHAR(16) NOT NULL DEFAULT 'available' COMMENT '状态: available/booked/expired',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_vacation_user_dates` (`user_id`, `start_date`, `end_date`),
  CONSTRAINT `fk_vacation_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户假期时间表';

-- ----------------------------------------------------------------------------
-- 4. 旅游目的地与景点基础库 (模块6)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `destinations` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(64) NOT NULL COMMENT '目的地城市/区域名',
  `province` VARCHAR(64) DEFAULT NULL COMMENT '所属省份',
  `country` VARCHAR(64) NOT NULL DEFAULT '中国' COMMENT '国家',
  `category` VARCHAR(32) NOT NULL DEFAULT 'leisure' COMMENT '类型: nature/culture/city/island/leisure',
  `avg_daily_budget` INT UNSIGNED NOT NULL DEFAULT 500 COMMENT '参考日均消费(元)',
  `best_seasons` JSON DEFAULT NULL COMMENT '最佳旅游季节数组',
  `tags` JSON DEFAULT NULL COMMENT '目的地特色标签',
  `description` TEXT DEFAULT NULL COMMENT '目的地简介',
  `cover_url` VARCHAR(255) DEFAULT NULL COMMENT '封面图URL',
  `is_hot` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否热门',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_dest_name` (`name`),
  KEY `idx_dest_hot` (`is_hot`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='旅游目的地表';

CREATE TABLE IF NOT EXISTS `attractions` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `destination_id` BIGINT UNSIGNED NOT NULL,
  `name` VARCHAR(100) NOT NULL COMMENT '景点名称',
  `category` VARCHAR(32) DEFAULT NULL COMMENT '景点类型',
  `ticket_price` DECIMAL(8,2) NOT NULL DEFAULT 0.00 COMMENT '参考门票(元)',
  `suggested_hours` DECIMAL(4,1) NOT NULL DEFAULT 2.0 COMMENT '建议游玩时长(小时)',
  `open_time` VARCHAR(64) DEFAULT NULL COMMENT '开放时间',
  `address` VARCHAR(255) DEFAULT NULL COMMENT '地址',
  `transport_info` VARCHAR(255) DEFAULT NULL COMMENT '交通路线信息',
  `tags` JSON DEFAULT NULL COMMENT '景点标签',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_attr_dest` (`destination_id`),
  CONSTRAINT `fk_attr_dest` FOREIGN KEY (`destination_id`) REFERENCES `destinations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='景点与交通信息表';

-- ----------------------------------------------------------------------------
-- 5. 旅行计划发布与 AI 需求解析 (模块4 & 模块5)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `travel_plans` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '发布者ID',
  `title` VARCHAR(128) NOT NULL COMMENT '计划标题',
  `destination_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联目的地ID',
  `destination_name` VARCHAR(64) NOT NULL COMMENT '目的地名称',
  `start_date` DATE NOT NULL COMMENT '期望出发日期',
  `end_date` DATE NOT NULL COMMENT '期望返程日期',
  `budget_min` INT UNSIGNED NOT NULL COMMENT '预算下限(元)',
  `budget_max` INT UNSIGNED NOT NULL COMMENT '预算上限(元)',
  `target_size` TINYINT UNSIGNED NOT NULL DEFAULT 4 COMMENT '期望团队人数',
  `raw_prompt` TEXT DEFAULT NULL COMMENT '用户原始自然语言需求',
  `parsed_constraints` JSON DEFAULT NULL COMMENT 'AI解析后的结构化约束JSON',
  `notes` TEXT DEFAULT NULL COMMENT '补充说明',
  `status` VARCHAR(16) NOT NULL DEFAULT 'open' COMMENT '状态: draft/open/matched/completed/cancelled',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_plan_user` (`user_id`),
  KEY `idx_plan_dest_status` (`destination_name`, `status`),
  KEY `idx_plan_dates` (`start_date`, `end_date`),
  CONSTRAINT `fk_plan_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_plan_dest` FOREIGN KEY (`destination_id`) REFERENCES `destinations` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='旅行计划发布表';

CREATE TABLE IF NOT EXISTS `ai_parse_logs` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT UNSIGNED DEFAULT NULL,
  `raw_text` TEXT NOT NULL COMMENT '原始自然语言输入',
  `parsed_json` JSON DEFAULT NULL COMMENT '解析结果JSON',
  `model_name` VARCHAR(64) NOT NULL COMMENT '调用模型名称',
  `latency_ms` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '响应耗时(毫秒)',
  `is_success` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否解析成功',
  `error_message` VARCHAR(255) DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_ai_log_user` (`user_id`),
  KEY `idx_ai_log_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI需求解析调用日志表';

-- ----------------------------------------------------------------------------
-- 6. 智能伙伴推荐记录 (模块7)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `match_recommendations` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `source_plan_id` BIGINT UNSIGNED NOT NULL COMMENT '源旅行计划ID',
  `target_plan_id` BIGINT UNSIGNED NOT NULL COMMENT '推荐匹配计划ID',
  `target_user_id` BIGINT UNSIGNED NOT NULL COMMENT '推荐伙伴用户ID',
  `total_score` DECIMAL(5,2) NOT NULL COMMENT '综合匹配分(0-100)',
  `time_score` DECIMAL(5,2) NOT NULL COMMENT '时间重合度得分',
  `budget_score` DECIMAL(5,2) NOT NULL COMMENT '预算兼容度得分',
  `interest_score` DECIMAL(5,2) NOT NULL COMMENT '兴趣相似度得分',
  `habit_score` DECIMAL(5,2) NOT NULL COMMENT '习惯契合度得分',
  `explanation` JSON DEFAULT NULL COMMENT '可解释推荐理由JSON',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_match_source` (`source_plan_id`, `total_score`),
  CONSTRAINT `fk_match_source_plan` FOREIGN KEY (`source_plan_id`) REFERENCES `travel_plans` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_match_target_plan` FOREIGN KEY (`target_plan_id`) REFERENCES `travel_plans` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_match_target_user` FOREIGN KEY (`target_user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='智能伙伴推荐记录表';

-- ----------------------------------------------------------------------------
-- 7. 多约束智能组队与团队招募管理 (模块8 & 模块9)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `teams` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '发起关联计划ID',
  `leader_id` BIGINT UNSIGNED NOT NULL COMMENT '队长用户ID',
  `name` VARCHAR(128) NOT NULL COMMENT '团队名称',
  `destination_name` VARCHAR(64) NOT NULL COMMENT '目的地',
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `budget_per_person` INT UNSIGNED NOT NULL DEFAULT 3000 COMMENT '人均预算(元)',
  `max_members` TINYINT UNSIGNED NOT NULL DEFAULT 4 COMMENT '人数上限',
  `compatibility_score` DECIMAL(5,2) DEFAULT NULL COMMENT '群体整体兼容性评分(0-100)',
  `description` TEXT DEFAULT NULL COMMENT '团队简介与招募要求',
  `status` VARCHAR(16) NOT NULL DEFAULT 'recruiting' COMMENT '状态: recruiting/formed/traveling/completed/disbanded',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_team_leader` (`leader_id`),
  KEY `idx_team_status` (`status`),
  CONSTRAINT `fk_team_plan` FOREIGN KEY (`plan_id`) REFERENCES `travel_plans` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_team_leader` FOREIGN KEY (`leader_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='旅行团队表';

CREATE TABLE IF NOT EXISTS `team_members` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `user_id` BIGINT UNSIGNED NOT NULL,
  `role` VARCHAR(16) NOT NULL DEFAULT 'member' COMMENT '角色: leader/member',
  `join_status` VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT '状态: active/left/removed',
  `joined_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_team_user` (`team_id`, `user_id`),
  KEY `idx_member_user` (`user_id`),
  CONSTRAINT `fk_member_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_member_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队成员表';

CREATE TABLE IF NOT EXISTS `team_applications` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '申请者或被邀请者ID',
  `type` VARCHAR(16) NOT NULL DEFAULT 'apply' COMMENT '类型: apply(申请)/invite(定向邀请)',
  `message` VARCHAR(255) DEFAULT NULL COMMENT '申请附言或邀请语',
  `status` VARCHAR(16) NOT NULL DEFAULT 'pending' COMMENT '状态: pending/approved/rejected/cancelled',
  `reviewed_by` BIGINT UNSIGNED DEFAULT NULL COMMENT '审核人ID',
  `reviewed_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_app_team_status` (`team_id`, `status`),
  KEY `idx_app_user` (`user_id`),
  CONSTRAINT `fk_app_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_app_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队招募申请与邀请表';

-- ----------------------------------------------------------------------------
-- 8. AI 行程规划与协同编辑 (模块10)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `itineraries` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `version` INT UNSIGNED NOT NULL DEFAULT 1 COMMENT '方案版本号',
  `title` VARCHAR(128) NOT NULL COMMENT '行程方案标题',
  `total_estimated_cost` DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '预估人均总花费',
  `conflict_warnings` JSON DEFAULT NULL COMMENT 'AI识别的时间/预算/偏好冲突列表',
  `ai_suggestions` JSON DEFAULT NULL COMMENT 'AI协调建议列表',
  `status` VARCHAR(16) NOT NULL DEFAULT 'draft' COMMENT '状态: draft/voting/confirmed',
  `created_by` BIGINT UNSIGNED DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_itin_team` (`team_id`),
  CONSTRAINT `fk_itin_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队行程方案表';

CREATE TABLE IF NOT EXISTS `itinerary_items` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `itinerary_id` BIGINT UNSIGNED NOT NULL,
  `day_number` TINYINT UNSIGNED NOT NULL COMMENT '第几天(从1开始)',
  `start_time` VARCHAR(16) DEFAULT NULL COMMENT '开始时间, 如09:00',
  `end_time` VARCHAR(16) DEFAULT NULL COMMENT '结束时间, 如11:30',
  `activity_title` VARCHAR(128) NOT NULL COMMENT '活动/景点标题',
  `attraction_id` BIGINT UNSIGNED DEFAULT NULL,
  `location` VARCHAR(128) DEFAULT NULL COMMENT '地点',
  `estimated_cost` DECIMAL(8,2) NOT NULL DEFAULT 0.00 COMMENT '预估费用(元)',
  `transport_mode` VARCHAR(32) DEFAULT NULL COMMENT '交通方式',
  `notes` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `sort_order` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当日排序',
  PRIMARY KEY (`id`),
  KEY `idx_item_itin_day` (`itinerary_id`, `day_number`, `sort_order`),
  CONSTRAINT `fk_item_itin` FOREIGN KEY (`itinerary_id`) REFERENCES `itineraries` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_item_attr` FOREIGN KEY (`attraction_id`) REFERENCES `attractions` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='每日行程明细表';

-- ----------------------------------------------------------------------------
-- 9. 团队费用管理 (模块11)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `team_expenses` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `payer_id` BIGINT UNSIGNED NOT NULL COMMENT '付款人ID',
  `category` VARCHAR(32) NOT NULL DEFAULT 'other' COMMENT '分类: transport/hotel/food/ticket/other',
  `title` VARCHAR(128) NOT NULL COMMENT '费用说明',
  `amount` DECIMAL(10,2) NOT NULL COMMENT '总金额(元)',
  `split_type` VARCHAR(16) NOT NULL DEFAULT 'equal' COMMENT '分摊方式: equal(AA)/custom(自定义)',
  `split_detail` JSON NOT NULL COMMENT '分摊明细, 如[{"user_id":1,"share":100.0}]',
  `expense_date` DATE NOT NULL COMMENT '消费日期',
  `notes` VARCHAR(255) DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_expense_team` (`team_id`),
  CONSTRAINT `fk_expense_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_expense_payer` FOREIGN KEY (`payer_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队AA费用记账表';

-- ----------------------------------------------------------------------------
-- 10. 团队协商管理 (模块12)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `team_messages` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '发送者ID(系统消息可为空)',
  `content` TEXT NOT NULL COMMENT '消息内容或行程变更记录',
  `msg_type` VARCHAR(16) NOT NULL DEFAULT 'text' COMMENT '类型: text/system/change_log',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_msg_team_time` (`team_id`, `created_at`),
  CONSTRAINT `fk_msg_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队沟通与变更记录表';

CREATE TABLE IF NOT EXISTS `team_votes` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `itinerary_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联行程方案ID',
  `creator_id` BIGINT UNSIGNED NOT NULL,
  `title` VARCHAR(128) NOT NULL COMMENT '投票主题',
  `options` JSON NOT NULL COMMENT '选项数组, 如[{"key":"A","label":"方案一"}]',
  `deadline` DATETIME DEFAULT NULL,
  `status` VARCHAR(16) NOT NULL DEFAULT 'open' COMMENT '状态: open/closed',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_vote_team` (`team_id`),
  CONSTRAINT `fk_vote_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='团队投票表决表';

CREATE TABLE IF NOT EXISTS `team_vote_records` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `vote_id` BIGINT UNSIGNED NOT NULL,
  `user_id` BIGINT UNSIGNED NOT NULL,
  `option_key` VARCHAR(32) NOT NULL COMMENT '选择的选项Key',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_vote_user` (`vote_id`, `user_id`),
  CONSTRAINT `fk_vrec_vote` FOREIGN KEY (`vote_id`) REFERENCES `team_votes` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_vrec_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='成员投票明细表';

-- ----------------------------------------------------------------------------
-- 11. 安全与信用管理 (模块13)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `safety_reports` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `reporter_id` BIGINT UNSIGNED NOT NULL COMMENT '举报人ID',
  `reported_user_id` BIGINT UNSIGNED NOT NULL COMMENT '被举报人ID',
  `team_id` BIGINT UNSIGNED DEFAULT NULL,
  `reason_type` VARCHAR(32) NOT NULL COMMENT '原因类型: fraud/harassment/no_show/other',
  `description` TEXT NOT NULL COMMENT '详细描述',
  `evidence_urls` JSON DEFAULT NULL COMMENT '凭证图片URL数组',
  `status` VARCHAR(16) NOT NULL DEFAULT 'pending' COMMENT '状态: pending/reviewing/resolved/dismissed',
  `handle_result` VARCHAR(255) DEFAULT NULL COMMENT '管理员处理意见',
  `handled_by` BIGINT UNSIGNED DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_report_status` (`status`),
  CONSTRAINT `fk_report_reporter` FOREIGN KEY (`reporter_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_report_reported` FOREIGN KEY (`reported_user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户举报与异常处理表';

CREATE TABLE IF NOT EXISTS `credit_logs` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT UNSIGNED NOT NULL,
  `team_id` BIGINT UNSIGNED DEFAULT NULL,
  `delta` DECIMAL(5,2) NOT NULL COMMENT '信用分变动值(可正可负)',
  `reason` VARCHAR(128) NOT NULL COMMENT '变动原因',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_credit_user` (`user_id`),
  CONSTRAINT `fk_credit_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='信用分变动日志表';

-- ----------------------------------------------------------------------------
-- 12. 旅行评价与统计 (模块14)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `trip_reviews` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT UNSIGNED NOT NULL,
  `reviewer_id` BIGINT UNSIGNED NOT NULL COMMENT '评价人ID',
  `target_user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '被评价伙伴ID(为空表示对团队整体评价)',
  `overall_rating` TINYINT UNSIGNED NOT NULL COMMENT '综合评分(1-5)',
  `punctuality_rating` TINYINT UNSIGNED DEFAULT 5 COMMENT '守时程度(1-5)',
  `cooperation_rating` TINYINT UNSIGNED DEFAULT 5 COMMENT '配合度(1-5)',
  `comment` TEXT DEFAULT NULL COMMENT '评价内容',
  `tags` JSON DEFAULT NULL COMMENT '评价标签',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_review_team` (`team_id`),
  KEY `idx_review_target` (`target_user_id`),
  CONSTRAINT `fk_review_team` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_review_reviewer` FOREIGN KEY (`reviewer_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='旅行评价反馈表';

SET FOREIGN_KEY_CHECKS = 1;
