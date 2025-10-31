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
