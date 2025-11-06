from typing import Callable, Any
from app.utils.cast import (
    parse_optional_int,
    parse_optional_float,
    parse_optional_bool,
    make_zero_filler,
)
from app.utils.service import make_planning_code_normalizer


# 列インデックス (0始まり) → フィールド名マップ
# None のところは「使用しない」列
COLUMN_MAP: list[str | None] = [
    "planning_code",           # 1
    "catalog_code",            # 2
    "page_number",   # 3
    None,                      # 4
    "slot_size",               # 5
    "slot_area",               # 6
    "catalog_item_code",       # 7
    "item_code",               # 8
    "label_for_printing",     # 9
    "price_inc_tax",  # 10
    None,  # 11
    "pos_x",  # 12
    "pos_y",  # 13
    "is_pair_disc",  # 14
    None,  # 15
    "is_effective_disc",  # 16
    None,  # 17
    "is_point_disc",  # 18
    None,  # 19
    "is_selectable_disc",  # 20
    None,  # 21
    None,  # 22
    "disc_type",  # 23
    "planning_phase_type",  # 24
    "is_next_price_increase",  # 25
    "volume_bonus_type",  # 26
    None,  # 27
    "price_ex_tax",  # 28
    None,  # 29
    "lead",  # 30
    None,  # 31
    "next_planning_type",  # 32
    "next_planning_code",  # 33
    "tasteable_days",  # 34
    "consumable_after_deliv",  # 35
    None,  # 36: アレルギー
    None,  # 37: コンタミ
    None,  # 38: グループ表示代表注文番号
    None,  # 39: 賞味期限・消費期限（おせち）
    None,  # 40: 最終加工地
    "image_code",  # 41: 画像ファイル名
    None,  # 42: 福引き
    "deliv_planning_type",  # 43: 配達企画
    "catalog_content_name",  # 44: 見出し
    None,  # 45: 赤ちゃんマーク
    None,  # 46: 菓子原材料1
    None,  # 47: 菓子原材料2
    None,  # 48: 菓子原材料3
    None,  # 49: 菓子原材料4
    None,  # 50: 菓子原材料5
    None,  # 51: 菓子原材料6
    None,  # 52: 販促・２個得設定値引き額（税込）
    "consumable_days",  # 53: 消費期限
    None,  # 54: ポイント景品のポイント数
    None,  # 55: ワイン味覚表現
    None,  # 56: ふーどアクション
    "deliv_temp_type",  # 57: お届け状態
    None,  # 58: ブランド区分
    None,  # 59: リサイクル
    None,  # 60: 組合員参加商品
    None,  # 61: ３kgパック
    None,  # 62: レンジマーク
    None,  # 63: オーブントースター
    None,  # 64: 揚げる
    None,  # 65: 畜産産直マーク
    "notice_text",  # 66: 注意表示
    None,  # 67: カロリー（kcal）
    None,  # 68: 食塩相当量（g）
    None,  # 69: 栄養表示単位
    None,  # 70: PBマーク
    None,  # 71: ボイル
    None,  # 72: フライパン
    None,  # 73: メーカー名
    None,  # 74: 原材料原産地
    None,  # 75: 酒マーク
    None,  # 76: 飲料規格マーク
    None,  # 77: 通常注文価格
    "spec_text",  # 78: 商品スペック
    None,  # 79: 洗濯マーク
    None,  # 80: 新物マーク
    None,  # 81: 骨とりマーク
    None,  # 82: スクリューキャップ
    None,  # 83: サンゴ
    None,  # 84: 植樹
    None,  # 85: 定価区分
    None,  # 86: 定価（書籍・CD）
    None,  # 87: 単位
    "limited_quantity",  # 88: 限定数量
    None,  # 89: プラ削減
    None,  # 90: 個数制限マーク
    None,  # 91: 定価（書籍・CD）税込
    None,  # 92: 直火（キッチンツール用）
    None,  # 93: ＩＨ（キッチンツール用）
    None,  # 94: オーブン（キッチンツール用）
    None,  # 95: レンジ（キッチンツール用）
    None,  # 96: グリル（キッチンツール用）
    None,  # 97: 食洗機（キッチンツール用）
    None,  # 98: 冷凍（キッチンツール用）
    None,  # 99: ○日間ＯＫ
    None,  # 100: 飼料米マーク
    None,  # 101: もったいない
    None,  # 102: 値引率
]

CAST_MAP: dict[str, Callable[[str], Any]] = {
    "planning_code": make_planning_code_normalizer(),
    "catalog_code": make_zero_filler(3),
    "page_number": parse_optional_int,
    "slot_size": lambda v: v or None,
    "slot_area": parse_optional_int,
    "catalog_item_code": make_zero_filler(6),
    "label_for_printing": lambda v: v or None,
    "item_code": make_zero_filler(8),
    "price_inc_tax": parse_optional_int,
    "pos_x": parse_optional_float,
    "pos_y": parse_optional_float,
    "is_pair_disc": parse_optional_bool,
    "is_effective_disc": parse_optional_bool,
    "is_point_disc": parse_optional_bool,
    "is_selectable_disc": parse_optional_bool,
    "disc_type": parse_optional_int,
    "planning_phase_type": parse_optional_int,
    "is_next_price_increase": parse_optional_bool,
    "volume_bonus_type": parse_optional_int,
    "price_ex_tax": parse_optional_int,
    "lead": lambda v: v or None,
    "next_planning_type": parse_optional_int,
    "next_planning_code": lambda v: v or None,
    "tasteable_days": parse_optional_int,
    "consumable_after_deliv": parse_optional_int,
    "image_code": lambda v: v or None,
    "deliv_planning_type": parse_optional_int,
    "consumable_days": parse_optional_int,
    "deliv_temp_type": parse_optional_int,
    "notice_text": lambda v: v or None,
    "spec_text": lambda v: v or None,
    "limited_quantity": parse_optional_int,
}
