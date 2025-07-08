from typing import Optional
from pydantic import BaseModel


class WebcataItemRecordSchema(BaseModel):
    planning_code: str
    catalog_code: str
    catalog_item_code: Optional[str] = None
    item_code: str
    label_for_printing: str
    price_ex_tax: Optional[int] = None
    price_inc_tax: Optional[int] = None
