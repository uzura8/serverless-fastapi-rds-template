from typing import Optional
from pydantic import BaseModel


class PlanningCatalogItemRecordSchema(BaseModel):
    planning_code: str
    catalog_code: str
    item_code: str
    label_for_printing: str
    page_number: Optional[int] = None
    slot_size: Optional[str] = None
    slot_area: Optional[int] = None
    catalog_item_code: Optional[str] = None
    price_inc_tax: Optional[int] = None
    pos_x: Optional[float] = None
    pos_y: Optional[float] = None
    is_pair_disc: Optional[bool] = None
    is_effective_disc: Optional[bool] = None
    is_point_disc: Optional[bool] = None
    is_selectable_disc: Optional[bool] = None
    disc_type: Optional[int] = None
    planning_phase_type: Optional[int] = None
    is_next_price_increase: Optional[bool] = None
    volume_bonus_type: Optional[int] = None
    price_ex_tax: Optional[int] = None
    lead: Optional[str] = None
    next_planning_type: Optional[int] = None
    next_planning_code: Optional[str] = None
    tasteable_days: Optional[int] = None
    consumable_after_deliv: Optional[int] = None
    image_code: Optional[str] = None
    deliv_planning_type: Optional[int] = None
    catalog_content_name: Optional[str] = None
    consumable_days: Optional[int] = None
    deliv_temp_type: Optional[int] = None
    notice_text: Optional[str] = None
    spec_text: Optional[str] = None
    limited_quantity: Optional[int] = None
