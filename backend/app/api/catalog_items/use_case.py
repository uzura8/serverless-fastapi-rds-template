from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination.bases import AbstractPage, AbstractParams
from fastapi_pagination.ext.sqlalchemy import apaginate
from app.repositories import PlanningCatalogPageItemRepository as PCPageItemRepository
from app.schemas.catalog_page_item import SortKey
from app.schemas.common.pagination import Order


class ListPlanningCatalogPageItems:
    def __init__(
        self,
        session: AsyncSession,
        repo: PCPageItemRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        *,
        params: AbstractParams,
        slot_area_min: Optional[float] = None,
        slot_area_max: Optional[float] = None,
        planning_code: Optional[str] = None,
        catalog_code: Optional[str] = None,
        item_code: Optional[str] = None,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ):
        q = self.repo.build_list_query(
            slot_area_min=slot_area_min,
            slot_area_max=slot_area_max,
            planning_code=planning_code,
            catalog_code=catalog_code,
            item_code=item_code,
            sort=sort,
            order=order,
        )
        return await apaginate(self.session, q, params=params)
