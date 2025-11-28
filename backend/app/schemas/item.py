from typing import Literal
from pydantic import Field
from .base import BaseSchema
from app.models.enums import DelivTempType

SortKey = Literal["code"]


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
    price_inc_tax: int | None = Field(
        default=None,
        description="組合員供給価格",
        ge=0,
        json_schema_extra={'example': 1100}
    )
    price_ex_tax: int | None = Field(
        default=None,
        description="本体価格",
        ge=0,
        json_schema_extra={'example': 1000}
    )
    lead: str | None = Field(
        default=None,
        description="商品案内文",
        json_schema_extra={
            'example': '北海道根釧地区の生乳を７２℃１５秒間で殺菌。乳脂肪分３．６％以上。製造翌々日お届け。'}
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


class ItemSchema(ItemBaseSchema):
    code: str = Field(
        description="商品コード",
        length=6,
        json_schema_extra={'example': '123456'}
    )
    last_planning_code: str | None = Field(
        default=None,
        description="参照する商品の企画回",
        length=8,
        json_schema_extra={'example': '20250450'}
    )
    last_catalog_code: str | None = Field(
        default=None,
        description="参照する商品のカタログコード",
        length=3,
        json_schema_extra={'example': '002'}
    )
    last_catalog_item_code: str | None = Field(
        default=None,
        description="参照する商品の注文番号",
        length=6,
        json_schema_extra={'example': '000101'}
    )


class ItemCreateSchema(ItemSchema):
    pass
