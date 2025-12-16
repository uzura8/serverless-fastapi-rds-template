DROP TABLE IF EXISTS `alembic_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `catalog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog` (
  `code` char(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `label` varchar(128) DEFAULT NULL COMMENT 'カタログ名',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`code`),
  CONSTRAINT `catalog_code_ck` CHECK (regexp_like(`code`,_utf8mb4'^[0-9]{3}$'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `catalog_content`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_content` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` bigint unsigned NOT NULL COMMENT '企画カタログID',
  `name` varchar(128) NOT NULL COMMENT 'カタログ見出し',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `catalog_content_planning_catalog_id_name_uq` (`planning_catalog_id`,`name`),
  CONSTRAINT `catalog_content_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE,
  CONSTRAINT `catalog_content_name_not_empty_ck` CHECK ((`name` <> _utf8mb4''))
) ENGINE=InnoDB AUTO_INCREMENT=72 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `catalog_content_planning_catalog_page`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_content_planning_catalog_page` (
  `catalog_content_id` bigint unsigned NOT NULL COMMENT 'catalog_content.id への外部キー',
  `planning_catalog_page_id` bigint unsigned NOT NULL COMMENT 'planning_catalog_page.id への外部キー',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`catalog_content_id`,`planning_catalog_page_id`),
  KEY `ix_ccpc_page` (`planning_catalog_page_id`),
  CONSTRAINT `catalog_content_planning_catalog_page_ibfk_1` FOREIGN KEY (`catalog_content_id`) REFERENCES `catalog_content` (`id`) ON DELETE CASCADE,
  CONSTRAINT `catalog_content_planning_catalog_page_ibfk_2` FOREIGN KEY (`planning_catalog_page_id`) REFERENCES `planning_catalog_page` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `item` (
  `code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT '商品コード',
  `last_planning_code` char(8) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '最後に出品された企画回',
  `last_catalog_code` char(3) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '最後に出品された企画回のカタログコード',
  `last_catalog_item_code` char(6) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '最後に出品された企画回の注文番号',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `label` varchar(255) NOT NULL,
  `label_for_printing` varchar(255) NOT NULL COMMENT '商品名(オリジナル)',
  `lead` text COMMENT '商品案内文',
  `image_code` varchar(36) DEFAULT NULL COMMENT '画像名',
  `price_inc_tax` int DEFAULT NULL COMMENT '組合員供給価格',
  `price_ex_tax` int DEFAULT NULL COMMENT '本体価格',
  `deliv_temp_type` enum('FROZEN','CHILLED','NORMAL') NOT NULL COMMENT 'お届け状態',
  PRIMARY KEY (`code`),
  CONSTRAINT `item_code_ck` CHECK (regexp_like(`code`,_utf8mb4'^[0-9]{8}$')),
  CONSTRAINT `item_last_catalog_code_ck` CHECK ((regexp_like(`last_catalog_code`,_utf8mb4'^[0-9]{3}$') or (`last_catalog_code` is null))),
  CONSTRAINT `item_last_catalog_item_code_ck` CHECK ((regexp_like(`last_catalog_item_code`,_utf8mb4'^[0-9]{6}$') or (`last_catalog_item_code` is null))),
  CONSTRAINT `item_last_planning_code_ck` CHECK ((regexp_like(`last_planning_code`,_utf8mb4'^[0-9]{8}$') or (`last_planning_code` is null)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `item_tag`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `item_tag` (
  `tag_id` bigint unsigned NOT NULL COMMENT 'タグID',
  `item_code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT '商品コード',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`tag_id`,`item_code`),
  UNIQUE KEY `item_tag_tag_id_item_code_uk` (`tag_id`,`item_code`),
  KEY `item_tag_item_code_idx` (`item_code`),
  KEY `item_tag_tag_id_idx` (`tag_id`),
  CONSTRAINT `item_tag_ibfk_1` FOREIGN KEY (`item_code`) REFERENCES `item` (`code`) ON DELETE CASCADE,
  CONSTRAINT `item_tag_ibfk_2` FOREIGN KEY (`tag_id`) REFERENCES `tag` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning` (
  `code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `label` varchar(24) NOT NULL,
  `label_short` varchar(5) NOT NULL COMMENT '企画回（短縮）',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`code`),
  CONSTRAINT `planning_code_ck` CHECK (regexp_like(`code`,_utf8mb4'^[0-9]{8}$'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_catalog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_catalog` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `planning_code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `catalog_code` char(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_planning_catalog_pair` (`planning_code`,`catalog_code`),
  KEY `catalog_code` (`catalog_code`),
  CONSTRAINT `planning_catalog_ibfk_1` FOREIGN KEY (`catalog_code`) REFERENCES `catalog` (`code`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_ibfk_2` FOREIGN KEY (`planning_code`) REFERENCES `planning` (`code`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_catalog_code_ck` CHECK (regexp_like(`catalog_code`,_utf8mb4'^[0-9]{3}$')),
  CONSTRAINT `planning_catalog_planning_code_ck` CHECK (regexp_like(`planning_code`,_utf8mb4'^[0-9]{8}$'))
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_catalog_item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_catalog_item` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` bigint unsigned NOT NULL,
  `catalog_item_code` char(6) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'カタログ注文番号',
  `item_code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT '商品コード',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `label` varchar(255) NOT NULL,
  `label_for_printing` varchar(255) NOT NULL COMMENT '商品名(オリジナル)',
  `lead` text COMMENT '商品案内文',
  `image_code` varchar(36) DEFAULT NULL COMMENT '画像名',
  `price_inc_tax` int DEFAULT NULL COMMENT '組合員供給価格',
  `price_ex_tax` int DEFAULT NULL COMMENT '本体価格',
  `deliv_temp_type` enum('FROZEN','CHILLED','NORMAL') NOT NULL COMMENT 'お届け状態',
  PRIMARY KEY (`id`),
  UNIQUE KEY `planning_catalog_item_planning_catalog_id_catalog_item_code_uq` (`planning_catalog_id`,`catalog_item_code`),
  CONSTRAINT `planning_catalog_item_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_item_catalog_item_code_ck` CHECK (regexp_like(`catalog_item_code`,_utf8mb4'^[0-9]{6}$')),
  CONSTRAINT `planning_catalog_item_item_code_ck` CHECK (regexp_like(`item_code`,_utf8mb4'^[0-9]{8}$'))
) ENGINE=InnoDB AUTO_INCREMENT=3117 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_catalog_item_detail`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_catalog_item_detail` (
  `planning_catalog_item_id` bigint unsigned NOT NULL COMMENT 'planning_catalog_item.id への外部キー・主キー, 1対1',
  `notice_text` text COMMENT '注意表示',
  `spec_text` text COMMENT '商品スペック',
  `tasteable_days` int DEFAULT NULL COMMENT '賞味期間',
  `consumable_days` int DEFAULT NULL COMMENT '消費期限',
  `consumable_after_deliv` int DEFAULT NULL COMMENT 'お届け後消費期間',
  `is_pair_disc` tinyint(1) NOT NULL DEFAULT '0' COMMENT '販促・２個得設定有無',
  `is_effective_disc` tinyint(1) NOT NULL DEFAULT '0' COMMENT '販促・得々設定有無',
  `is_point_disc` tinyint(1) NOT NULL DEFAULT '0' COMMENT '販促・ポイント設定有無',
  `is_selectable_disc` tinyint(1) NOT NULL DEFAULT '0' COMMENT '販促・よりどり設定有無',
  `disc_type` enum('PRICE_DOWN','LOWEST_PRICE','SPECIAL_PRICE','CONTINUOUS_SPECIAL_PRICE','COOP_SPECIAL_PRICE') DEFAULT NULL COMMENT 'セールマーク',
  `planning_phase_type` enum('NEW','END','RENEWAL','FIRST_OF_SEASON','LAST_OF_SEASON','ONE_TIME_ONLY') DEFAULT NULL COMMENT '新・終',
  `is_next_price_increase` tinyint(1) NOT NULL DEFAULT '0' COMMENT '次回値上げ',
  `volume_bonus_type` enum('NONE','SALE','BULK') DEFAULT NULL COMMENT '増量セール',
  `next_planning_type` enum('NEXT_WEEK','WEEK_AFTER_NEXT','UNDECIDED','PLANNING_SPECIFIED') DEFAULT NULL COMMENT '次回予定サイクル',
  `next_planning_code` char(8) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '次回予定回',
  `deliv_planning_type` enum('NEXT_WEEK','WEEK_AFTER_NEXT','THREE_WEEKS_LATER','FOUR_WEEKS_OR_LATER') DEFAULT NULL COMMENT '配達企画',
  `limited_quantity` int DEFAULT NULL COMMENT '限定数量',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`planning_catalog_item_id`),
  CONSTRAINT `planning_catalog_item_detail_ibfk_1` FOREIGN KEY (`planning_catalog_item_id`) REFERENCES `planning_catalog_item` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_catalog_page`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_catalog_page` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `planning_catalog_id` bigint unsigned NOT NULL COMMENT '企画カタログID',
  `page_number` smallint unsigned NOT NULL COMMENT 'ページ番号',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `pl_cata_page_planning_catalog_id_page_number_uq` (`planning_catalog_id`,`page_number`),
  CONSTRAINT `planning_catalog_page_ibfk_1` FOREIGN KEY (`planning_catalog_id`) REFERENCES `planning_catalog` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=133 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_catalog_page_item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_catalog_page_item` (
  `planning_catalog_page_id` bigint unsigned NOT NULL COMMENT 'planning_catalog_page.id への FK',
  `planning_catalog_item_id` bigint unsigned NOT NULL COMMENT 'planning_catalog_item.id への FK',
  `slot_size` char(9) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '使用コマ数: ''横@縦'' 形式 (例: ''2@3'')',
  `slot_area` decimal(10,3) DEFAULT NULL COMMENT 'コマ面積: slot_size より計算',
  `pos_x` decimal(10,3) DEFAULT NULL COMMENT '掲載位置 X軸（コマ数）',
  `pos_y` decimal(10,3) DEFAULT NULL COMMENT '掲載位置 Y軸（コマ数）',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`planning_catalog_page_id`,`planning_catalog_item_id`),
  KEY `planning_catalog_item_id` (`planning_catalog_item_id`),
  KEY `ix_pcpi_slot_area` (`slot_area`),
  CONSTRAINT `planning_catalog_page_item_ibfk_1` FOREIGN KEY (`planning_catalog_item_id`) REFERENCES `planning_catalog_item` (`id`) ON DELETE CASCADE,
  CONSTRAINT `planning_catalog_page_item_ibfk_2` FOREIGN KEY (`planning_catalog_page_id`) REFERENCES `planning_catalog_page` (`id`) ON DELETE CASCADE,
  CONSTRAINT `pcpi_pos_x_ck` CHECK (((`pos_x` is null) or (`pos_x` >= 0))),
  CONSTRAINT `pcpi_pos_y_ck` CHECK (((`pos_y` is null) or (`pos_y` >= 0)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `planning_item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planning_item` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `planning_code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT '企画回コード',
  `item_code` char(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT '商品コード',
  `is_new_item` tinyint(1) NOT NULL DEFAULT '0' COMMENT '新規登録商品フラグ（当該企画回で初めてマスタ登録された商品）',
  `source_catalog_code` char(3) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '元の catalog_code',
  `source_catalog_item_code` char(6) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL COMMENT '元の catalog_item_code',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `planning_item_planning_code_item_code_uq` (`planning_code`,`item_code`),
  KEY `item_code` (`item_code`),
  CONSTRAINT `planning_item_ibfk_1` FOREIGN KEY (`item_code`) REFERENCES `item` (`code`) ON DELETE CASCADE,
  CONSTRAINT `planning_item_ibfk_2` FOREIGN KEY (`planning_code`) REFERENCES `planning` (`code`) ON DELETE CASCADE,
  CONSTRAINT `planning_item_item_code_ck` CHECK (regexp_like(`item_code`,_utf8mb4'^[0-9]{8}$')),
  CONSTRAINT `planning_item_planning_code_ck` CHECK (regexp_like(`planning_code`,_utf8mb4'^[0-9]{8}$'))
) ENGINE=InnoDB AUTO_INCREMENT=2177 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `tag`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tag` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT 'タグID',
  `name` varchar(50) NOT NULL COMMENT 'タグ名',
  `planning_code_from` varchar(8) DEFAULT NULL COMMENT '開始企画回',
  `planning_code_to` varchar(8) DEFAULT NULL COMMENT '終了企画回',
  `show_in_category_menu` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'カテゴリメニュー表示対象',
  `created_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  `updated_at` timestamp(6) NOT NULL DEFAULT (now(6)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `tag_name_uk` (`name`),
  CONSTRAINT `tag_planning_code_range_ck` CHECK (((`planning_code_from` is null) or (`planning_code_to` is null) or (`planning_code_from` <= `planning_code_to`)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
