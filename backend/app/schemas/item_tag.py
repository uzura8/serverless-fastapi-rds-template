# app/schemas/item_tag.py
from __future__ import annotations

from pydantic import Field
from app.schemas.base import BaseSchema
from app.schemas.common.item import ItemCode
from app.schemas.mixins import seq_id_field, HasItemCodes


class ItemTagBaseSchema(BaseSchema):
    """item_tag テーブル1行分の共通形"""
    item_code: ItemCode = Field(
        alias="itemCode",
        description="商品コード",
        json_schema_extra={"example": "01234567"},
    )

    tag_id: int = seq_id_field(
        alias="tagId",
        description="タグID",
    )


class ItemTagSchema(ItemTagBaseSchema):
    pass


class CreateItemTagByTagSchema(BaseSchema):
    item_code: ItemCode = Field(
        alias="itemCode",
        description="商品コード",
        json_schema_extra={"example": "01234567"},
    )


class BatchCreateItemTagsByTagSchema(HasItemCodes):
    item_codes: list[ItemCode] | None = Field(
        alias="itemCodes",
        description="商品コード（複数）",
        min_length=1,
        json_schema_extra={"example": ["01234567", "12345678", "23456789"]},
    )


class BatchDeleteItemTagsByTagSchema(HasItemCodes):
    item_codes: list[ItemCode] = Field(
        alias="itemCodes",
        description="削除対象の商品コード（複数）",
        min_length=1,
        json_schema_extra={"example": ["38407553", "38407554"]},
    )
