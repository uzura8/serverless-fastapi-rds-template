from typing import TypedDict, Optional


class ItemUpsertPayload(TypedDict, total=False):
    """
    Upsert用の内部DTO（ソース非依存）。
    CSV/API/DB などの出所に関係なく、リポジトリが必要とする最小形。
    """
    code: str
    label_for_printing: str
    last_planning_code: Optional[str]
    last_catalog_code: Optional[str]
    last_catalog_item_code: Optional[str]
    price_inc_tax: Optional[int]
    price_ex_tax: Optional[int]
    lead: Optional[str]
    image_code: Optional[str]
    deliv_temp_type: Optional[str]
