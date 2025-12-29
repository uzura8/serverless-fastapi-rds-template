from typing import Generic, TypeVar
from pydantic import Field
from app.schemas.base import BaseSchema

TItem = TypeVar("TItem")
TMeta = TypeVar("TMeta", bound=BaseSchema)


class ListBaseResponse(BaseSchema, Generic[TItem, TMeta]):
    """List系レスポンスの共通部分"""
    items: list[TItem]
    meta: TMeta


class CursorListResponse(ListBaseResponse[TItem, TMeta], Generic[TItem, TMeta]):
    """Cursor based pagination"""
    page_token: str | None = Field(default=None, alias="pageToken")


class PagerListResponse(ListBaseResponse[TItem, TMeta], Generic[TItem, TMeta]):
    """Offset/page based pagination"""
    total: int
    page: int
    count: int
    pages: int
