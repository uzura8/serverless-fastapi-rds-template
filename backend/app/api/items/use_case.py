from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import ItemRepository
from app.schemas.item import SortKey
from app.schemas.common.pagination import Order


class ListItems:
    def __init__(
        self,
        session: AsyncSession,
        repo: ItemRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    def execute(
        self,
        *,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ):
        return self.repo.build_list_query(
            sort=sort,
            order=order,
        )
