# app/api/items/use_case.py
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination.bases import AbstractPage, AbstractParams
from fastapi_pagination.ext.sqlalchemy import apaginate
from app.repositories import ItemRepository
from app.schemas.item import SortKey, ItemSchema
from app.schemas.common.pagination import Order


class ListItems:
    def __init__(
        self,
        session: AsyncSession,
        repo: ItemRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        *,
        params: AbstractParams,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ) -> AbstractPage[ItemSchema]:
        q = self.repo.build_list_query(
            sort=sort,
            order=order,
        )
        return await apaginate(self.session, q, params=params)
