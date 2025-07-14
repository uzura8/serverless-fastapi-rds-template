from typing import Optional
from pydantic import BaseModel, Field, model_validator
from app.schemas.base import BaseSchema
from app.schemas.catalog_page_item import CatalogPageItemSchema


class SlotAreaParams(BaseModel):
    slot_area_min: Optional[float] = Field(None, ge=0.0, alias="slotAreaMin")
    slot_area_max: Optional[float] = Field(None, ge=0.0, alias="slotAreaMax")

    # Pydantic V2 では root_validator → model_validator
    @model_validator(mode="after")
    def check_min_le_max(self):
        if self.slot_area_max is not None and self.slot_area_min > self.slot_area_max:
            raise ValueError(
                "slotAreaMin must be less than or equal to slotAreaMax")
        return self


class GetPCPageItemsResponse(BaseSchema):
    items: list[CatalogPageItemSchema]
    total: int
    page: int
    size: int
    total_pages: int
