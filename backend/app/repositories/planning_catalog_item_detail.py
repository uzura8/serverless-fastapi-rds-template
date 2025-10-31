from typing import Any
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.planning_catalog_item_detail import PlanningCatalogItemDetailCreateSchema

from app.db.session import get_session
from app.models import PlanningCatalogItemDetailModel
from .base import BaseRepository


class PlanningCatalogItemDetailRepository(BaseRepository[
    PlanningCatalogItemDetailModel,
    PlanningCatalogItemDetailCreateSchema
]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningCatalogItemDetailModel, session)

    async def upsert(self, data: dict[str, Any], is_flush: bool = False) -> PlanningCatalogItemDetailModel:
        pl_cat_item_id = data.get("planning_catalog_item_id")
        stmt = select(PlanningCatalogItemDetailModel).where(
            PlanningCatalogItemDetailModel.planning_catalog_item_id == pl_cat_item_id,
        )
        result = await self.session.execute(stmt)

        payload = self._filter_payload(data)
        item = result.scalar_one_or_none()
        if item is None:
            item = PlanningCatalogItemDetailModel(**payload)
            self.session.add(item)
        else:
            for k, v in data.items():
                setattr(item, k, v)
        if is_flush:
            await self.session.flush()
        return item
