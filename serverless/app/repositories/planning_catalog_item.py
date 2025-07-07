from typing import Any
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.planning_catalog_item import PlanningCatalogItemCreateSchema

from app.db.session import get_session
from app.models import PlanningCatalogItemModel
from .base import BaseRepository


class PlanningCatalogItemRepository(BaseRepository[
    PlanningCatalogItemModel,
    PlanningCatalogItemCreateSchema
]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningCatalogItemModel, session)

    async def upsert(self, data: dict[str, Any], is_flush: bool = False) -> PlanningCatalogItemModel:
        stmt = select(PlanningCatalogItemModel).where(
            PlanningCatalogItemModel.planning_catalog_id == data["planning_catalog_id"],
            PlanningCatalogItemModel.catalog_item_code == data["catalog_item_code"],
        )
        result = await self.session.execute(stmt)

        payload = self._filter_payload(data)
        pci = result.scalar_one_or_none()
        if pci is None:
            pci = PlanningCatalogItemModel(**payload)
            self.session.add(pci)
        else:
            for k, v in data.items():
                setattr(pci, k, v)
        if is_flush:
            await self.session.flush()
        return pci
