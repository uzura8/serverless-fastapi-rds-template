from typing import Optional
from pydantic import Field
from .base import BaseSchema
from app.models.enums import (
    DiscType,
    PlanningPhaseType,
    VolumeBonusType,
    NextPlanningType,
    DelivPlanningType,
)


class PlanningCatalogItemDetailBaseSchema(BaseSchema):
    price_ex_tax: int | None = Field(
        default=None,
        description="本体価格",
        ge=0,
        json_schema_extra={'example': 1000}
    )
    notice_text: str | None = Field(
        default=None,
        description="注意表示",
        json_schema_extra={'example': '開封後はお早めにお召し上がりください。'}
    )
    spec_text: str | None = Field(
        default=None,
        description="商品スペック",
        json_schema_extra={'example': '【セット内容】豚ひき肉80g、野菜148g［玉ねぎ、ミニトマト、人参］'}
    )
    tasteable_days: int | None = Field(
        default=None,
        description="賞味期間",
        ge=0,
        json_schema_extra={'example': 30}
    )
    consumable_days: int | None = Field(
        default=None,
        description="消費期限",
        ge=0,
        json_schema_extra={'example': 7}
    )
    consumable_after_deliv: int | None = Field(
        default=None,
        description="お届け後消費期間",
        ge=0,
        json_schema_extra={'example': 3}
    )
    is_pair_disc: bool = Field(
        default=False,
        description="販促・２個得設定有無",
    )
    is_effective_disc: bool = Field(
        default=False,
        description="販促・得々設定有無",
    )
    is_point_disc: bool = Field(
        default=False,
        description="販促・ポイント設定有無",
    )
    is_selectable_disc: bool = Field(
        default=False,
        description="販促・よりどり設定有無",
    )
    disc_type: Optional[DiscType] = Field(
        default=None,
        description="セールマーク（DiscType 列挙値）"
    )
    planning_phase_type: Optional[PlanningPhaseType] = Field(
        default=None,
        description="新・終（PlanningPhaseType 列挙値）"
    )
    is_next_price_increase: bool = False
    volume_bonus_type: Optional[VolumeBonusType] = Field(
        default=None,
        description="増量セール（VolumeBonusType 列挙値）"
    )
    next_planning_type: Optional[NextPlanningType] = Field(
        default=None,
        description="次回予定サイクル（NextPlanningType 列挙値）"
    )
    next_planning_code: Optional[str] = Field(
        default=None,
        description="次回予定回"
    )
    deliv_planning_type: Optional[DelivPlanningType] = Field(
        default=None,
        description="配達企画（DelivPlanningType 列挙値）"
    )
    limited_quantity: Optional[int] = Field(
        default=None,
        description="限定数量"
    )


class PlanningCatalogItemDetailSchema(PlanningCatalogItemDetailBaseSchema):
    planning_catalog_item_id: int


class PlanningCatalogItemDetailCreateSchema(PlanningCatalogItemDetailSchema):
    pass
