from typing import Optional
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.repositories import PlanningCatalogPageItemRepository as PCPageItemRepository
from app.schemas.catalog_page_item import SortKey
from app.schemas.common.pagination import Order


class ListPlanningCatalogPageItems:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: PCPageItemRepository = Depends(PCPageItemRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    def execute(
        self,
        *,
        slot_area_min: Optional[float] = None,
        slot_area_max: Optional[float] = None,
        planning_code: Optional[str] = None,
        catalog_code: Optional[str] = None,
        item_code: Optional[str] = None,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ):
        return self.repo.build_list_query(
            slot_area_min=slot_area_min,
            slot_area_max=slot_area_max,
            planning_code=planning_code,
            catalog_code=catalog_code,
            item_code=item_code,
            sort=sort,
            order=order,
        )
