from typing import TypeVar
from fastapi import Query
from fastapi_pagination.default import Params as BaseParams
from fastapi_pagination import Page
from fastapi_pagination.customization import (
    CustomizedPage,
    UseParamsFields,
    UseFieldsAliases,
)

COUNT_QUERY = Query(
    20,
    ge=1,
    le=100,
    alias="count",
    description="1ページあたりの件数",
)


class CustomParams(BaseParams):
    """入力側の page / count を定義（size→alias='count'）"""
    page: int = Query(
        1,
        ge=1,
        alias="page",
        description="ページ番号（1以上）",
    )
    size: int = COUNT_QUERY


T = TypeVar("T")

CustomPage = CustomizedPage[
    Page[T],
    UseParamsFields(
        size=COUNT_QUERY,
    ),
    UseFieldsAliases(
        size="count",
    ),
]

# ---- 型チェック専用の別名（Pylance対策）----
# Python 3.12+ (PEP 695) なら type alias のジェネリク版が使える
type CustomPageT[T] = Page[T]

__all__ = ("CustomParams", "CustomPage", "CustomPageT")
