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


class PlanningCatalogItemBaseSchema(BaseSchema):
    catalog_item_code: str = Field(
        description="注文番号",
        length=8,
        json_schema_extra={'example': '12345678'}
    )
    planning_catalog_id: int = Field(
        description="企画カタログID",
        ge=1,
        json_schema_extra={'example': 1}
    )
    item_code: str = Field(
        description="商品コード",
        length=6,
        json_schema_extra={'example': '123456'}
    )
    label: str = Field(
        description="商品名",
        max_length=255,
        json_schema_extra={'example': 'こんせん72牛乳 1000ml'}
    )
    label_for_printing: str = Field(
        description="商品名(カタログ用)",
        max_length=255,
        json_schema_extra={'example': 'こんせん７２牛乳　１０００ｍｌ'}
    )
    lead: str | None = Field(
        default=None,
        description="商品案内文",
        json_schema_extra={
            'example': '北海道根釧地区の生乳を７２℃１５秒間で殺菌。乳脂肪分３．６％以上。製造翌々日お届け。'}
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
    image_code: str | None = Field(
        default=None,
        description="画像識別子",
        max_length=36,
        json_schema_extra={'example': 'COP10_09_591_2024042'}
    )
    price_inc_tax: int | None = Field(
        default=None,
        description="組合員供給価格",
        ge=0,
        json_schema_extra={'example': 2000}
    )
    price_ex_tax: int | None = Field(
        default=None,
        description="本体価格",
        ge=0,
        json_schema_extra={'example': 1852}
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


class PlanningCatalogItemSchema(PlanningCatalogItemBaseSchema):
    id: int


class PlanningCatalogItemCreateSchema(PlanningCatalogItemSchema):
    pass
