from fastapi import Depends
from app.db.session import get_session
from app.models import CatalogContentPlanningCatalogPageModel
from app.schemas.catalog_content_planning_catalog_page import CatalogContentPlanningCatalogPageSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


# catalog_content_planning_catalog_page
class CatalogContentPlanningCatalogPageRepository(
    BaseRepository[CatalogContentPlanningCatalogPageModel,
                   CatalogContentPlanningCatalogPageSchema]
):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(CatalogContentPlanningCatalogPageModel, session)

    async def get_or_create(
        self, catalog_content_id: int, planning_catalog_page_id: int
    ) -> CatalogContentPlanningCatalogPageModel:
        """
        catalog_content_id と planning_catalog_page_id に対応する CatalogContentPlanningCatalogPageModel を取得し、
        存在しなければ自動登録する
        """
        stmt = select(CatalogContentPlanningCatalogPageModel).where(
            CatalogContentPlanningCatalogPageModel.catalog_content_id == catalog_content_id,
            CatalogContentPlanningCatalogPageModel.planning_catalog_page_id == planning_catalog_page_id
        )
        res = await self.session.execute(stmt)
        page_item = res.scalars().first()
        if page_item is None:
            page_item = CatalogContentPlanningCatalogPageModel(
                catalog_content_id=catalog_content_id,
                planning_catalog_page_id=planning_catalog_page_id
            )
            self.session.add(page_item)
        return page_item
