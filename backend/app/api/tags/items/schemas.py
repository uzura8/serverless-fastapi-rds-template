# app/api/tags/items/schemas.py
from __future__ import annotations

from typing import Literal, Optional
from pydantic import Field
from app.schemas.base import BaseSchema
from app.schemas.common.response import CursorListResponse
from app.schemas.common.pagination import Order
from app.schemas.common.item import ItemCode
from app.schemas.item_tag import (
    ItemTagSchema,
    CreateItemTagByTagSchema,
    BatchCreateItemTagsByTagSchema,
    BatchDeleteItemTagsByTagSchema,
)
from app.schemas.item import ItemSchema
from app.schemas.tag import TagSchema
from app.schemas.common.planning import PlanningCode


class GetTagItemsQuery(BaseSchema):
    """
    GET /tags/{tagId}/items のクエリ
    """
    count: int = Field(default=20, ge=1, le=100, description="取得件数")
    order: Order = Field(default="asc", description="並び順（id順）")
    page_token: str | None = Field(
        default=None, alias="pageToken", description="追加読み込み用トークン")
    planning_code: PlanningCode | None = None


class GetTagItemsMeta(BaseSchema):
    tag: TagSchema | None = Field(
        default=None, description="withDetail=1 のときだけ返す")


class GetTagItemsResponse(CursorListResponse[ItemSchema, GetTagItemsMeta]):
    # meta は常に {} を返したいなら default_factory
    meta: GetTagItemsMeta = Field(default_factory=GetTagItemsMeta)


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
