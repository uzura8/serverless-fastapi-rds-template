# app/api/tags/items/schemas.py
from __future__ import annotations

from pydantic import Field
from app.schemas.base import BaseSchema
from app.schemas.common.item import ItemCode
from app.schemas.item_tag import (
    ItemTagSchema,
    CreateItemTagByTagSchema,
    BatchCreateItemTagsByTagSchema,
    BatchDeleteItemTagsByTagSchema,
)


class PostItemTagRequest(CreateItemTagByTagSchema):
    pass


class PostItemTagResponse(ItemTagSchema):
    pass


class PostItemTagsBatchRequest(BatchCreateItemTagsByTagSchema):
    pass


class PostItemTagsBatchResponse(BaseSchema):
    items: list[ItemTagSchema]
    skipped_item_codes: list[ItemCode] = Field(
        default_factory=list, alias="skippedItemCodes")


class PostItemTagsBatchDeleteRequest(BatchDeleteItemTagsByTagSchema):
    pass


class PostItemTagsBatchDeleteResponse(BaseSchema):
    deleted_item_codes: list[ItemCode] = Field(
        default_factory=list, alias="deletedItemCodes")
    skipped_item_codes: list[ItemCode] = Field(
        default_factory=list, alias="skippedItemCodes")
