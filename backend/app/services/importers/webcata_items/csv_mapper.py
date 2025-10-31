from typing import Callable, Any
from app.utils.cast import make_zero_filler
from app.utils.string import to_doublebyte


COLUMN_MAP: list[str | None] = [
    "planning_code",       # 企画回（CSV 1 列目）
    "catalog_code",        # 媒体コード（2 列目）
    "catalog_item_code",   # 注文番号（3 列目）
    "item_code",           # 商品コード（4 列目）
    "label_for_printing",  # 商品名（5 列目）
    "price_ex_tax",        # 税抜き価格（6 列目）
    "price_inc_tax",       # 税込み価格（7 列目）
]

CAST_MAP: dict[str, Callable[[str], Any]] = {
    "planning_code": str,
    "catalog_code": make_zero_filler(3),
    "catalog_item_code": make_zero_filler(6),
    "item_code": make_zero_filler(8),
    "label_for_printing": lambda raw: to_doublebyte(raw or ""),
    "price_ex_tax": int,
    "price_inc_tax": int,
}
