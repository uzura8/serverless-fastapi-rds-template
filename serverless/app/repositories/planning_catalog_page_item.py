from typing import Any
from fastapi import Depends
from app.db.session import get_session
from app.models import PlanningCatalogPageItemModel
from app.schemas.planning_catalog_page_item import PlanningCatalogPageItemSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


# planning_catalog_page_item
class PlanningCatalogPageItemRepository(
    BaseRepository[PlanningCatalogPageItemModel, PlanningCatalogPageItemSchema]
):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningCatalogPageItemModel, session)

    async def upsert_by_planning_catalog_item(
        self,
        planning_catalog_page_id: int,
        planning_catalog_item_id: int,
        data: dict[str, Any],
    ) -> PlanningCatalogPageItemModel:
        """
        planning_catalog_page_id と planning_catalog_item_id に対応する PlanningCatalogPageItemModel を取得し、
        存在しなければ自動登録する。
        """
        stmt = select(PlanningCatalogPageItemModel).where(
            PlanningCatalogPageItemModel.planning_catalog_page_id == planning_catalog_page_id,
            PlanningCatalogPageItemModel.planning_catalog_item_id == planning_catalog_item_id,
        )
        res = await self.session.execute(stmt)
        payload = self._filter_payload(data)
        payload.pop("slot_area", None)
        page_item = res.scalars().first()
        if page_item is None:
            page_item = PlanningCatalogPageItemModel(
                planning_catalog_page_id=planning_catalog_page_id,
                planning_catalog_item_id=planning_catalog_item_id,
                **payload
            )
            self.session.add(page_item)
        else:
            for k, v in payload.items():
                setattr(page_item, k, v)
        return page_item
