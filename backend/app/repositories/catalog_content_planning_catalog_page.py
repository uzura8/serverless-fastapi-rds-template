from typing import Any
from app.models import CatalogContentPlanningCatalogPageModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogContentPlanningCatalogPageRepository(
    BaseRepository[CatalogContentPlanningCatalogPageModel]
):
    def __init__(self, session: AsyncSession):
        super().__init__(CatalogContentPlanningCatalogPageModel, session)

    async def get_or_create(
        self,
        catalog_content_id: int,
        planning_catalog_page_id: int,
        *,
        flush_on_create: bool = False
    ) -> CatalogContentPlanningCatalogPageModel:
        """
        catalog_content_id と planning_catalog_page_id に対応する CatalogContentPlanningCatalogPageModel を取得し、
        存在しなければ自動登録する
        """
        stmt = select(CatalogContentPlanningCatalogPageModel).where(
            CatalogContentPlanningCatalogPageModel.catalog_content_id == catalog_content_id,
            CatalogContentPlanningCatalogPageModel.planning_catalog_page_id == planning_catalog_page_id,
        )
        res = await self.session.execute(stmt)
        ccpcp = res.scalars().first()
        if ccpcp is not None:
            return ccpcp

        ccpcp = CatalogContentPlanningCatalogPageModel(
            catalog_content_id=catalog_content_id,
            planning_catalog_page_id=planning_catalog_page_id,
        )
        self.session.add(ccpcp)
        if flush_on_create:
            await self.session.flush([ccpcp])  # PK確定

        return ccpcp
