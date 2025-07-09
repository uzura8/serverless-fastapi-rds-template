from pydantic import Field
from .base import BaseSchema
from app.models.enums import DelivTempType


class ItemBaseSchema(BaseSchema):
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
    # 画像名は最大36文字まで
    image_code: str | None = Field(
        default=None,
        description="画像名",
        max_length=36,
        json_schema_extra={'example': 'COP10_09_591_2024042'}
    )
    deliv_temp_type: DelivTempType = Field(
        default=DelivTempType.NORMAL,
        description="お届け状態",
        json_schema_extra={
            'example': DelivTempType.NORMAL.value
        }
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


class ItemSchema(ItemBaseSchema):
    code: str = Field(
        description="商品コード",
        length=6,
        json_schema_extra={'example': '123456'}
    )
    last_price_inc_tax: int | None = Field(
        default=None,
        description="最終企画価格",
        ge=0,
        json_schema_extra={'example': 2000}
    )
    last_planning_code: int | None = Field(
        default=None,
        description="最後に出品された企画回",
        ge=0,
        json_schema_extra={'example': 1234}
    )
    last_planning_catalog_code: int | None = Field(
        default=None,
        description="最後に出品された企画回のカタログコード",
        ge=0,
        json_schema_extra={'example': 2}
    )


class ItemCreateSchema(ItemSchema):
    pass
