# app/api/dependencies.py
from fastapi import Query
from fastapi_pagination import Params


def pagination_params(
    page: int = Query(1, ge=1, description="ページ番号（1始まり）"),
    size: int = Query(20, ge=1, le=100, description="1ページあたりの件数"),
) -> Params:
    return Params(page=page, size=size)
