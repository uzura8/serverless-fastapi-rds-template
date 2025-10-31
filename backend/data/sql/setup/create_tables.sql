--
-- Table structure for table `catalog`
--
DROP TABLE IF EXISTS `catalog`;
CREATE TABLE `catalog` (
  `code` varchar(3) COLLATE utf8mb4_general_ci NOT NULL,
  `label` varchar(128) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT 'カタログ名',
  PRIMARY KEY (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `catalog_content`
--
DROP TABLE IF EXISTS `catalog_content`;
CREATE TABLE `catalog_content` (
  `id` int NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` int NOT NULL,
  `name` varchar(128) COLLATE utf8mb4_general_ci NOT NULL COMMENT 'カタログ見出し',
  PRIMARY KEY (`id`),
  UNIQUE KEY `catalog_content_planning_catalog_id_name_uq` (`planning_catalog_id`,`name`),
  CONSTRAINT `catalog_content_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `catalog_content_planning_catalog_page`
--
DROP TABLE IF EXISTS `catalog_content_planning_catalog_page`;
CREATE TABLE `catalog_content_planning_catalog_page` (
  `catalog_content_id` int NOT NULL COMMENT 'catalog_content.id への外部キー',
  `planning_catalog_page_id` int NOT NULL COMMENT 'planning_catalog_page.id への外部キー',
  PRIMARY KEY (`catalog_content_id`,`planning_catalog_page_id`),
  KEY `planning_catalog_page_id` (`planning_catalog_page_id`),
  CONSTRAINT `catalog_content_planning_catalog_page_ibfk_1` FOREIGN KEY (`catalog_content_id`) REFERENCES `catalog_content` (`id`) ON DELETE CASCADE,
  CONSTRAINT `catalog_content_planning_catalog_page_ibfk_2` FOREIGN KEY (`planning_catalog_page_id`) REFERENCES `planning_catalog_page` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `item`
--
DROP TABLE IF EXISTS `item`;
CREATE TABLE `item` (
  `code` varchar(8) COLLATE utf8mb4_general_ci NOT NULL,
  `last_price_inc_tax` int DEFAULT NULL COMMENT '最終企画価格',
  `last_planning_code` varchar(8) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '最後に出品された企画回',
  `last_planning_catalog_code` varchar(3) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '最後に出品された企画回のカタログコード',
  `label` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `label_for_printing` varchar(255) COLLATE utf8mb4_general_ci NOT NULL COMMENT '商品名(オリジナル)',
  `lead` text COLLATE utf8mb4_general_ci COMMENT '商品案内文',
  `notice_text` text COLLATE utf8mb4_general_ci COMMENT '注意表示',
  `spec_text` text COLLATE utf8mb4_general_ci COMMENT '商品スペック',
  `image_code` varchar(36) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '画像名',
  `deliv_temp_type` enum('FROZEN','CHILLED','NORMAL') COLLATE utf8mb4_general_ci NOT NULL COMMENT 'お届け状態',
  `tasteable_days` int DEFAULT NULL COMMENT '賞味期間',
  `consumable_days` int DEFAULT NULL COMMENT '消費期限',
  `consumable_after_deliv` int DEFAULT NULL COMMENT 'お届け後消費期間',
  PRIMARY KEY (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning`
--
DROP TABLE IF EXISTS `planning`;
CREATE TABLE `planning` (
  `code` varchar(8) COLLATE utf8mb4_general_ci NOT NULL,
  `label` varchar(24) COLLATE utf8mb4_general_ci NOT NULL,
  `label_short` varchar(5) COLLATE utf8mb4_general_ci NOT NULL COMMENT '企画回（短縮）',
  PRIMARY KEY (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning_catalog`
--
DROP TABLE IF EXISTS `planning_catalog`;
CREATE TABLE `planning_catalog` (
  `id` int NOT NULL AUTO_INCREMENT,
  `planning_code` varchar(8) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `catalog_code` varchar(3) COLLATE utf8mb4_general_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_planning_catalog_pair` (`planning_code`,`catalog_code`),
  KEY `catalog_code` (`catalog_code`),
  CONSTRAINT `planning_catalog_ibfk_1` FOREIGN KEY (`planning_code`) REFERENCES `planning` (`code`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `planning_catalog_ibfk_2` FOREIGN KEY (`catalog_code`) REFERENCES `catalog` (`code`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning_catalog_item`
--
DROP TABLE IF EXISTS `planning_catalog_item`;
CREATE TABLE `planning_catalog_item` (
  `id` int NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` int NOT NULL,
  `catalog_item_code` varchar(6) COLLATE utf8mb4_general_ci NOT NULL COMMENT '注文番号',
  `item_code` varchar(8) COLLATE utf8mb4_general_ci NOT NULL,
  `price_inc_tax` int DEFAULT NULL COMMENT '組合員供給価格',
  `price_ex_tax` int DEFAULT NULL COMMENT '本体価格',
  `label` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `label_for_printing` varchar(255) COLLATE utf8mb4_general_ci NOT NULL COMMENT '商品名(オリジナル)',
  `lead` text COLLATE utf8mb4_general_ci COMMENT '商品案内文',
  `notice_text` text COLLATE utf8mb4_general_ci COMMENT '注意表示',
  `spec_text` text COLLATE utf8mb4_general_ci COMMENT '商品スペック',
  `image_code` varchar(36) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '画像名',
  `deliv_temp_type` enum('FROZEN','CHILLED','NORMAL') COLLATE utf8mb4_general_ci NOT NULL COMMENT 'お届け状態',
  `tasteable_days` int DEFAULT NULL COMMENT '賞味期間',
  `consumable_days` int DEFAULT NULL COMMENT '消費期限',
  `consumable_after_deliv` int DEFAULT NULL COMMENT 'お届け後消費期間',
  PRIMARY KEY (`id`),
  UNIQUE KEY `planning_catalog_item_planning_catalog_id_catalog_item_code_uq` (`planning_catalog_id`,`catalog_item_code`),
  KEY `item_code` (`item_code`),
  CONSTRAINT `planning_catalog_item_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_item_ibfk_2` FOREIGN KEY (`item_code`) REFERENCES `item` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning_catalog_item_detail`
--
DROP TABLE IF EXISTS `planning_catalog_item_detail`;
CREATE TABLE `planning_catalog_item_detail` (
  `planning_catalog_item_id` int NOT NULL COMMENT 'planning_catalog_item.id への外部キー・主キー',
  `catalog_item_code` varchar(6) COLLATE utf8mb4_general_ci NOT NULL COMMENT '注文番号',
  `planning_catalog_id` int NOT NULL,
  `is_pair_disc` int NOT NULL COMMENT '販促・２個得設定有無',
  `is_effective_disc` tinyint(1) NOT NULL COMMENT '販促・得々設定有無',
  `is_point_disc` tinyint(1) NOT NULL COMMENT '販促・ポイント設定有無',
  `is_selectable_disc` tinyint(1) NOT NULL COMMENT '販促・よりどり設定有無',
  `disc_type` enum('PRICE_DOWN','LOWEST_PRICE','SPECIAL_PRICE','CONTINUOUS_SPECIAL_PRICE','COOP_SPECIAL_PRICE') COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT 'セールマーク',
  `planning_phase_type` enum('NEW','END','RENEWAL','FIRST_OF_SEASON','LAST_OF_SEASON','ONE_TIME_ONLY') COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '新・終',
  `is_next_price_increase` tinyint(1) NOT NULL COMMENT '次回値上げ',
  `volume_bonus_type` enum('NONE','SALE','BULK') COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '増量セール',
  `next_planning_type` enum('NEXT_WEEK','WEEK_AFTER_NEXT','UNDECIDED','PLANNING_SPECIFIED') COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '次回予定サイクル',
  `next_planning_code` varchar(8) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '次回予定回',
  `deliv_planning_type` enum('NEXT_WEEK','WEEK_AFTER_NEXT','THREE_WEEKS_LATER','FOUR_WEEKS_OR_LATER') COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '配達企画',
  `limited_quantity` int DEFAULT NULL COMMENT '限定数量',
  PRIMARY KEY (`planning_catalog_item_id`),
  KEY `planning_catalog_id` (`planning_catalog_id`),
  CONSTRAINT `planning_catalog_item_detail_ibfk_1` FOREIGN KEY (`planning_catalog_item_id`) REFERENCES `planning_catalog_item` (`id`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_item_detail_ibfk_2` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning_catalog_page`
--
DROP TABLE IF EXISTS `planning_catalog_page`;
CREATE TABLE `planning_catalog_page` (
  `id` int NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` int NOT NULL,
  `page_number` int NOT NULL COMMENT 'ページ番号',
  PRIMARY KEY (`id`),
  UNIQUE KEY `pl_cata_page_planning_catalog_id_page_number_uq` (`planning_catalog_id`,`page_number`),
  CONSTRAINT `planning_catalog_page_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Table structure for table `planning_catalog_page_item`
--
DROP TABLE IF EXISTS `planning_catalog_page_item`;
CREATE TABLE `planning_catalog_page_item` (
  `planning_catalog_page_id` int NOT NULL COMMENT 'planning_catalog_page.id への FK',
  `planning_catalog_item_id` int NOT NULL COMMENT 'planning_catalog_item.id への FK',
  `slot_size` varchar(9) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '使用コマ数',
  `slot_area` float DEFAULT NULL COMMENT 'コマ面積: slot_size より計算',
  `pos_x` float DEFAULT NULL COMMENT '掲載位置 X軸（コマ数）',
  `pos_y` float DEFAULT NULL COMMENT '掲載位置 Y軸（コマ数）',
  PRIMARY KEY (`planning_catalog_page_id`,`planning_catalog_item_id`),
  KEY `planning_catalog_item_id` (`planning_catalog_item_id`),
  CONSTRAINT `planning_catalog_page_item_ibfk_1` FOREIGN KEY (`planning_catalog_page_id`) REFERENCES `planning_catalog_page` (`id`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_page_item_ibfk_2` FOREIGN KEY (`planning_catalog_item_id`) REFERENCES `planning_catalog_item` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
